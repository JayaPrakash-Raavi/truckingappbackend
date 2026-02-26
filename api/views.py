import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .hos_logic import calculate_hos_plan
import base64
import os

class RouteView(APIView):
    def post(self, request):
        data = request.data
        current_loc = data.get('current_location')
        pickup_loc = data.get('pickup_location')
        dropoff_loc = data.get('dropoff_location')
        cycle_used = float(data.get('cycle_used', 0))

        if not all([current_loc, pickup_loc, dropoff_loc]):
            return Response({"error": "Missing locations"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # 1. Geocode locations
            coords = {
                'current': self.geocode(current_loc),
                'pickup': self.geocode(pickup_loc),
                'dropoff': self.geocode(dropoff_loc)
            }

            # 2. Get Route from Current -> Pickup -> Dropoff
            # using OSRM
            route_data = self.get_route(
                coords['current'], coords['pickup'], coords['dropoff']
            )

            # 3. Calculate HOS
            # route_data returns total distance (meters) and duration (seconds)
            total_miles = route_data['distance'] * 0.000621371
            total_drive_hours = route_data['duration'] / 3600.0

            hos_plan, total_days, timeline = calculate_hos_plan(
                total_miles, total_drive_hours, cycle_used
            )

            from .pdf_generator import generate_pdf_logs
            pdf_b64 = generate_pdf_logs(hos_plan, total_days)

            return Response({
                "route_coordinates": route_data['coordinates'],
                "waypoints": {
                    "origin": coords['current'],
                    "pickup": coords['pickup'],
                    "destination": coords['dropoff']
                },
                "total_miles": round(total_miles, 2),
                "total_drive_hours": round(total_drive_hours, 2),
                "hos_plan": hos_plan,
                "timeline": timeline,
                "pdf_base64": pdf_b64
            })

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def geocode(self, address):
        # OpenStreetMap Nominatim
        url = "https://nominatim.openstreetmap.org/search"
        params = {'q': address, 'format': 'json', 'limit': 1, 'countrycodes': 'us'}
        headers = {'User-Agent': 'FullStackEldApp/1.0'}
        response = requests.get(url, params=params, headers=headers)
        if response.status_code == 200 and len(response.json()) > 0:
            data = response.json()[0]
            return [float(data['lon']), float(data['lat'])]
        raise Exception(f"Could not geocode {address}")

    def get_route(self, current, pickup, dropoff):
        # OSRM Profile driving
        coords_str = f"{current[0]},{current[1]};{pickup[0]},{pickup[1]};{dropoff[0]},{dropoff[1]}"
        url = f"http://router.project-osrm.org/route/v1/driving/{coords_str}?overview=full&geometries=geojson"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data['code'] == 'Ok':
                route = data['routes'][0]
                return {
                    'distance': route['distance'],
                    'duration': route['duration'],
                    'coordinates': route['geometry']['coordinates']
                }
        raise Exception("Could not fetch route from OSRM")

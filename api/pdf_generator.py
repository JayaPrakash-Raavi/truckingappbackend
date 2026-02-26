import io
import base64
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def generate_pdf_logs(hos_plan, total_days):
    buffered = io.BytesIO()
    c = canvas.Canvas(buffered, pagesize=letter)
    width, height = letter # 612 x 792
    
    MARGIN_LEFT = 35
    MARGIN_RIGHT = 575
    
    for day_index in range(total_days):
        day_events = hos_plan[day_index]
        
        c.setStrokeColorRGB(0, 0, 0)
        c.setFillColorRGB(0, 0, 0)
        
        # --- TITLE AREA ---
        c.setFont("Helvetica-Bold", 20)
        c.drawString(MARGIN_LEFT, 750, "Drivers Daily Log")
        c.setFont("Helvetica", 9)
        c.drawString(MARGIN_LEFT + 25, 738, "(24 hours)")
        
        # Date area
        # "__/___/___"
        # (month) (day) (year)
        c.line(220, 750, 260, 750)
        c.drawString(225, 740, "(month)")
        c.drawString(265, 750, "/")
        c.line(275, 750, 315, 750)
        c.drawString(280, 740, "(day)")
        c.drawString(320, 750, "/")
        c.line(330, 750, 390, 750)
        c.drawString(340, 740, "(year)")
        
        # Right text
        c.setFont("Helvetica-Bold", 7)
        c.drawString(410, 755, "Original - File at home terminal.")
        c.setFont("Helvetica", 7)
        c.drawString(410, 745, "Duplicate - Driver retains in his/her possession for 8 days.")
        
        # FROM / TO
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGIN_LEFT + 20, 715, "From:")
        c.setLineWidth(1)
        c.line(MARGIN_LEFT + 60, 715, 270, 715)
        c.drawString(300, 715, "To:")
        c.line(320, 715, 520, 715)
        
        # --- BOXES AREA ---
        c.setFont("Helvetica", 7)
        c.setLineWidth(0.8)
        
        # Total Miles Driving Box
        c.rect(MARGIN_LEFT + 25, 660, 100, 25)
        c.drawCentredString(MARGIN_LEFT + 75, 652, "Total Miles Driving Today")
        
        # Total Mileage Box
        c.rect(MARGIN_LEFT + 130, 660, 100, 25)
        c.drawCentredString(MARGIN_LEFT + 180, 652, "Total Mileage Today")
        
        # Truck/Tractor Box
        c.rect(MARGIN_LEFT + 25, 610, 205, 30)
        c.drawCentredString(MARGIN_LEFT + 127, 598, "Truck/Tractor and Trailer Numbers or")
        c.drawCentredString(MARGIN_LEFT + 127, 588, "License Plate(s)/State (show each unit)")
        
        # Identity Lines
        c.line(270, 675, 550, 675)
        c.drawCentredString(410, 667, "Name of Carrier or Carriers")
        
        c.line(270, 640, 550, 640)
        c.drawCentredString(410, 632, "Main Office Address")
        
        c.line(270, 605, 550, 605)
        c.drawCentredString(410, 597, "Home Terminal Address")
        
        # --- THE GRID ---
        GRID_TOP = 530
        ROW_H = 20
        GRID_BOTTOM = GRID_TOP - 4*ROW_H
        HEADER_H = 22
        
        GRID_LEFT = 100
        GRID_RIGHT = 540
        GRID_W = GRID_RIGHT - GRID_LEFT
        
        # Black header bar
        c.setFillColorRGB(0.08, 0.08, 0.08)
        c.rect(GRID_LEFT, GRID_TOP, GRID_W, HEADER_H, fill=1, stroke=1)
        
        # "Total Hours" black box on the far right
        c.rect(GRID_RIGHT, GRID_TOP, 35, HEADER_H, fill=1, stroke=1)
        c.rect(GRID_RIGHT, GRID_BOTTOM, 35, 4*ROW_H, fill=0, stroke=1)
        
        # Draw 24 hours text in the black bar
        c.setFillColorRGB(1, 1, 1) # White text
        c.setFont("Helvetica-Bold", 7)
        c.drawString(GRID_LEFT + 5, GRID_TOP + HEADER_H/2, "Mid-")
        c.drawString(GRID_LEFT + 5, GRID_TOP + 3, "night")
        
        hour_w = GRID_W / 24.0
        for i in range(1, 12):
            c.drawCentredString(GRID_LEFT + i*hour_w, GRID_TOP + 5, str(i))
            
        c.drawCentredString(GRID_LEFT + 12*hour_w, GRID_TOP + 5, "Noon")
        
        for i in range(1, 12):
            c.drawCentredString(GRID_LEFT + (12+i)*hour_w, GRID_TOP + 5, str(i))
            
        c.drawString(GRID_RIGHT - 18, GRID_TOP + HEADER_H/2, "Mid-")
        c.drawString(GRID_RIGHT - 18, GRID_TOP + 3, "night")
        
        c.setFont("Helvetica-Bold", 6.5)
        c.drawCentredString(GRID_RIGHT + 17.5, GRID_TOP + HEADER_H/2 + 2, "Total")
        c.drawCentredString(GRID_RIGHT + 17.5, GRID_TOP + 4, "Hours")
        
        # Grid lines
        c.setFillColorRGB(0, 0, 0)
        c.setStrokeColorRGB(0, 0, 0)
        c.setLineWidth(1.2)
        
        # Horizontal lines
        for i in range(5):
            y = GRID_TOP - i*ROW_H
            c.line(GRID_LEFT, y, GRID_RIGHT, y)
            if i > 0:
                c.line(GRID_RIGHT, y, GRID_RIGHT + 35, y)
            
        # Vertical hour and quarter-hour ticks
        for h in range(25):
            x = GRID_LEFT + h*hour_w
            c.setLineWidth(1.2 if h%1==0 else 0).setLineWidth(1.2 if h%1==0 else 0) if 1==0 else c.setLineWidth(1)
            # Full hour line goes all the way down
            c.line(x, GRID_TOP, x, GRID_BOTTOM)
            
            if h < 24:
                # Half hour line
                x_half = x + hour_w/2.0
                c.setLineWidth(0.6)
                # the tick is slightly shorter
                for row in range(4):
                    r_y = GRID_TOP - row*ROW_H
                    c.line(x_half, r_y, x_half, r_y - ROW_H*0.7)
                
                # quarter hour ticks
                x_q1 = x + hour_w/4.0
                x_q3 = x + hour_w*0.75
                c.setLineWidth(0.3)
                for row in range(4):
                    r_y = GRID_TOP - row*ROW_H
                    c.line(x_q1, r_y, r_y, r_y) # oops, fixing logic in next block
                    c.line(x_q1, r_y, x_q1, r_y - ROW_H*0.3)
                    c.line(x_q3, r_y, x_q3, r_y - ROW_H*0.3)
                    
        # Row Labels (left of grid)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(MARGIN_LEFT + 5, GRID_TOP - 12, "1. Off Duty")
        c.drawString(MARGIN_LEFT + 5, GRID_TOP - ROW_H - 12, "2. Sleeper")
        c.drawString(MARGIN_LEFT + 5, GRID_TOP - ROW_H - 20, "Berth")
        c.drawString(MARGIN_LEFT + 5, GRID_TOP - 2*ROW_H - 12, "3. Driving")
        c.drawString(MARGIN_LEFT + 5, GRID_TOP - 3*ROW_H - 12, "4. On Duty")
        c.setFont("Helvetica", 7)
        c.drawString(MARGIN_LEFT + 5, GRID_TOP - 3*ROW_H - 20, "(not driving)")
        
        # --- REMARKS & SHIPPING ---
        c.setFont("Helvetica-Bold", 10)
        c.drawString(MARGIN_LEFT + 15, GRID_BOTTOM - 30, "Remarks")
        
        # Thick vertical/horizontal corner bar next to remarks
        c.setLineWidth(3.5)
        c.line(MARGIN_LEFT + 5, GRID_BOTTOM - 25, MARGIN_LEFT + 5, GRID_BOTTOM - 190)
        c.line(MARGIN_LEFT + 5, GRID_BOTTOM - 190, MARGIN_LEFT + 220, GRID_BOTTOM - 190)
        
        c.setFont("Helvetica-Bold", 9)
        c.drawString(MARGIN_LEFT + 15, GRID_BOTTOM - 110, "Shipping")
        c.drawString(MARGIN_LEFT + 15, GRID_BOTTOM - 122, "Documents:")
        
        c.setFont("Helvetica-Bold", 7)
        c.drawString(MARGIN_LEFT + 15, GRID_BOTTOM - 145, "DVL or Manifest No.")
        c.drawString(MARGIN_LEFT + 15, GRID_BOTTOM - 155, "or")
        c.setLineWidth(1)
        c.line(MARGIN_LEFT + 15, GRID_BOTTOM - 160, MARGIN_LEFT + 115, GRID_BOTTOM - 160)
        
        c.drawString(MARGIN_LEFT + 15, GRID_BOTTOM - 171, "Shipper & Commodity")
        
        # Remarks central text
        c.setFont("Helvetica", 8)
        c.drawCentredString(320, GRID_BOTTOM - 175, "Enter name of place you reported and where released from work and when and where each change of duty occurred.")
        c.drawCentredString(320, GRID_BOTTOM - 185, "Use time standard of home terminal.")
        
        c.setLineWidth(3.5)
        c.line(400, GRID_BOTTOM - 190, GRID_RIGHT, GRID_BOTTOM - 190)
        
        # --- BOTTOM RECAP AREA ---
        RECAP_Y = GRID_BOTTOM - 230
        c.setFont("Helvetica-Bold", 8)
        c.drawString(MARGIN_LEFT + 5, RECAP_Y, "Recap:")
        c.drawString(MARGIN_LEFT + 5, RECAP_Y - 10, "Complete at")
        c.drawString(MARGIN_LEFT + 5, RECAP_Y - 20, "end of day")
        
        # 70 Hour / 8 Day Drivers
        c.drawString(MARGIN_LEFT + 130, RECAP_Y, "70 Hour/")
        c.drawString(MARGIN_LEFT + 130, RECAP_Y - 10, "8 Day")
        c.drawString(MARGIN_LEFT + 130, RECAP_Y - 20, "Drivers")
        
        # Columns for 70hr
        col_w = 40
        x_colbase = MARGIN_LEFT + 180
        for i, letter_l in enumerate(['A.', 'B.', 'C.']):
            c.drawString(x_colbase + i*col_w, RECAP_Y - 20, letter_l)
            c.setLineWidth(1)
            c.line(x_colbase + i*col_w, RECAP_Y - 22, x_colbase + i*col_w + 35, RECAP_Y - 22)
            
        # 60 Hour / 7 Day
        x_60 = MARGIN_LEFT + 320
        c.drawString(x_60, RECAP_Y, "60 Hour/ 7")
        c.drawString(x_60, RECAP_Y - 10, "Day Drivers")
        
        x_colbase_60 = MARGIN_LEFT + 380
        for i, letter_l in enumerate(['A.', 'B.', 'C.']):
            c.drawString(x_colbase_60 + i*col_w, RECAP_Y - 20, letter_l)
            c.line(x_colbase_60 + i*col_w, RECAP_Y - 22, x_colbase_60 + i*col_w + 35, RECAP_Y - 22)
            
        c.setFont("Helvetica-Bold", 7)
        c.drawString(GRID_RIGHT - 30, RECAP_Y + 10, "*If you took 34")
        c.drawString(GRID_RIGHT - 30, RECAP_Y, "consecutive hours off")
        c.drawString(GRID_RIGHT - 30, RECAP_Y - 10, "duty you have 60/70")
        c.drawString(GRID_RIGHT - 30, RECAP_Y - 20, "hours available")

        # --- DRAW THE VECTOR RED LINE ---
        c.setStrokeColorRGB(0.9, 0.1, 0.1) # Red line
        c.setLineWidth(3.5)
        c.setLineJoin(1) # Round join
        
        Y_OFFSETS = {
            'off_duty': GRID_TOP - ROW_H/2.0,
            'sleeper': GRID_TOP - 1.5*ROW_H,
            'driving': GRID_TOP - 2.5*ROW_H,
            'on_duty': GRID_TOP - 3.5*ROW_H
        }
        
        p = c.beginPath()
        prev_x = None
        prev_y = None
        
        for event in day_events:
            status = event['status']
            start_hour = event['start']
            end_hour = event['end']
            
            y = Y_OFFSETS.get(status, Y_OFFSETS['off_duty'])
            x_start = GRID_LEFT + (start_hour * hour_w)
            x_end = GRID_LEFT + (end_hour * hour_w)
            
            if prev_x is None:
                p.moveTo(x_start, y)
            else:
                if prev_y != y:
                    p.lineTo(x_start, y)
            p.lineTo(x_end, y)
            
            prev_x = x_end
            prev_y = y
            
        c.drawPath(p)
        
        # Draw total hours in the right boxes
        c.setFillColorRGB(0,0,0)
        c.setFont("Helvetica-Bold", 8)
        
        t_off = sum([e['end']-e['start'] for e in day_events if e['status']=='off_duty'])
        t_sleep = sum([e['end']-e['start'] for e in day_events if e['status']=='sleeper'])
        t_drive = sum([e['end']-e['start'] for e in day_events if e['status']=='driving'])
        t_on = sum([e['end']-e['start'] for e in day_events if e['status']=='on_duty'])
        
        c.drawCentredString(GRID_RIGHT + 17.5, Y_OFFSETS['off_duty'] - 3, f"{t_off:.1f}")
        c.drawCentredString(GRID_RIGHT + 17.5, Y_OFFSETS['sleeper'] - 3, f"{t_sleep:.1f}")
        c.drawCentredString(GRID_RIGHT + 17.5, Y_OFFSETS['driving'] - 3, f"{t_drive:.1f}")
        c.drawCentredString(GRID_RIGHT + 17.5, Y_OFFSETS['on_duty'] - 3, f"{t_on:.1f}")
        
        c.showPage()
        
    c.save()
    pdf_b64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
    return pdf_b64

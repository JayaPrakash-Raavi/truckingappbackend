def calculate_hos_plan(total_miles, total_drive_hours, cycle_used):
    # Driver specs
    MAX_DRIVE_HOURS = 11.0
    MAX_ON_DUTY_HOURS = 14.0
    MAX_CYCLE_HOURS = 70.0
    REQUIRED_OFF_DUTY = 10.0
    BREAK_AFTER_DRIVE = 8.0
    BREAK_DURATION = 0.5
    FUEL_INTERVAL_MILES = 1000.0
    FUEL_DURATION = 0.25 # 15 mins
    PICKUP_DROPOFF_DURATION = 1.0 # 1 hour

    average_speed = total_miles / total_drive_hours if total_drive_hours > 0 else 60.0

    timeline = []
    
    current_time = 0.0 # Start at hour 0 or day start
    cycle_remaining = MAX_CYCLE_HOURS - float(cycle_used)
    
    shift_drive_used = 0.0
    shift_on_duty_used = 0.0
    consecutive_drive_used = 0.0
    
    miles_since_fuel = 0.0
    miles_remaining = total_miles
    
    def log_event(status, duration, label=""):
        nonlocal current_time, shift_on_duty_used, shift_drive_used, consecutive_drive_used, cycle_remaining
        if duration == 0:
            return
            
        timeline.append({
            'start': current_time,
            'end': current_time + duration,
            'status': status,
            'duration': duration,
            'label': label
        })
        current_time += duration
        
        if status in ['driving', 'on_duty']:
            shift_on_duty_used += duration
            cycle_remaining -= duration
            if status == 'driving':
                shift_drive_used += duration
                consecutive_drive_used += duration
        elif status == 'off_duty':
            # Reset shift limits if off duty >= 10 hours
            if duration >= REQUIRED_OFF_DUTY:
                shift_drive_used = 0.0
                shift_on_duty_used = 0.0
                consecutive_drive_used = 0.0
            else:
                consecutive_drive_used = 0.0 # Any break >= 30 mins resets consecutive drive
                
    # 1. Pickup
    log_event('on_duty', PICKUP_DROPOFF_DURATION, 'Load Pickup at Origin')
    
    while miles_remaining > 0:
        # Check if we need 10 hour break due to 14 hour shift or 11 hour drive or 70 hour cycle
        if shift_on_duty_used >= MAX_ON_DUTY_HOURS or shift_drive_used >= MAX_DRIVE_HOURS or cycle_remaining <= 0:
            log_event('off_duty', REQUIRED_OFF_DUTY, '10-Hour Shift Reset')
            if cycle_remaining <= 0:
                cycle_remaining = MAX_CYCLE_HOURS
                timeline[-1]['duration'] = 34.0
                timeline[-1]['end'] += 24.0
                timeline[-1]['label'] = '34-Hour Cycle Reset'
                current_time += 24.0
            continue
            
        # Check 30 min break
        if consecutive_drive_used >= BREAK_AFTER_DRIVE:
            log_event('off_duty', BREAK_DURATION, '30-Minute DOT Break')
            continue
            
        # Check fueling
        if miles_since_fuel >= FUEL_INTERVAL_MILES:
            log_event('on_duty', FUEL_DURATION, '15-Minute Fuel Stop')
            miles_since_fuel = 0.0
            continue
            
        # Calculate how much we can drive in this chunk
        drive_chunk = min(
            MAX_DRIVE_HOURS - shift_drive_used,
            MAX_ON_DUTY_HOURS - shift_on_duty_used,
            BREAK_AFTER_DRIVE - consecutive_drive_used,
            cycle_remaining,
            (FUEL_INTERVAL_MILES - miles_since_fuel) / average_speed,
            miles_remaining / average_speed
        )
        
        if drive_chunk > 0:
            log_event('driving', drive_chunk, 'Driving')
            miles_remaining -= drive_chunk * average_speed
            miles_since_fuel += drive_chunk * average_speed
            
    # 3. Dropoff
    if shift_on_duty_used + PICKUP_DROPOFF_DURATION > MAX_ON_DUTY_HOURS or cycle_remaining - PICKUP_DROPOFF_DURATION < 0:
        if cycle_remaining - PICKUP_DROPOFF_DURATION < 0:
            log_event('off_duty', 34.0, '34-Hour Cycle Reset')
            cycle_remaining = MAX_CYCLE_HOURS
        else:
            log_event('off_duty', REQUIRED_OFF_DUTY, '10-Hour Shift Reset')
            
    log_event('on_duty', PICKUP_DROPOFF_DURATION, 'Dropoff at Destination')
    
    # Calculate days based on total time
    total_hours = current_time
    total_days = int((total_hours / 24) + 1)
    
    # Format timeline per day
    daily_logs = []
    
    for day in range(total_days):
        day_start = day * 24.0
        day_end = (day + 1) * 24.0
        
        day_events = []
        for event in timeline:
            if event['end'] <= day_start or event['start'] >= day_end:
                continue # Outside this day
            
            # Event overlaps with this day
            ev_start = max(event['start'], day_start) - day_start
            ev_end = min(event['end'], day_end) - day_start
            
            day_events.append({
                'start': ev_start,
                'end': ev_end,
                'status': event['status'] # Only basic status info for PDF drawing needs
            })
            
        daily_logs.append(day_events)
        
    return daily_logs, total_days, timeline

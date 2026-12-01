import datetime

def process_hours_calculation(start_time_str: str, end_time_str: str, break_minutes: int = 0) -> dict:
    """
    Calculates exact elapsed hours and minutes between start and end times, 
    accounting for overnight shifts and unpaid break deductions.
    """
    try:
        # Parse start and end time (format HH:MM or HH:MM:SS)
        start_t = datetime.datetime.strptime(start_time_str, "%H:%M").time()
        end_t = datetime.datetime.strptime(end_time_str, "%H:%M").time()

        dummy_date = datetime.date(2026, 1, 1)
        dt_start = datetime.datetime.combine(dummy_date, start_t)
        dt_end = datetime.datetime.combine(dummy_date, end_t)

        # Handle overnight shift (e.g. start at 10 PM, end at 6 AM)
        if dt_end <= dt_start:
            dt_end += datetime.timedelta(days=1)

        raw_delta = dt_end - dt_start
        total_raw_minutes = int(raw_delta.total_seconds() // 60)

        # Deduct unpaid break
        break_mins = max(0, int(break_minutes or 0))
        net_minutes = max(0, total_raw_minutes - break_mins)

        hours = net_minutes // 60
        minutes = net_minutes % 60

        decimal_hours = round(net_minutes / 60.0, 2)
        total_seconds = net_minutes * 60

        formatted_time = f"{hours} Hours {minutes} Minutes" if hours > 0 else f"{minutes} Minutes"

        return {
            "success": True,
            "startTime": start_t.strftime("%I:%M %p"),
            "endTime": end_t.strftime("%I:%M %p"),
            "breakMinutes": break_mins,
            "formattedTime": formatted_time,
            "hours": hours,
            "minutes": minutes,
            "decimalHours": f"{decimal_hours:.2f} hrs",
            "totalMinutes": f"{net_minutes:,} mins",
            "totalSeconds": f"{total_seconds:,} secs"
        }
    except Exception as e:
        raise ValueError(f"Hours calculation failed: {str(e)}")

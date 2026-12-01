import datetime
from dateutil.relativedelta import relativedelta

def get_zodiac_sign(day: int, month: int) -> str:
    if (month == 3 and day >= 21) or (month == 4 and day <= 19):
        return "Aries ♈"
    elif (month == 4 and day >= 20) or (month == 5 and day <= 20):
        return "Taurus ♉"
    elif (month == 5 and day >= 21) or (month == 6 and day <= 20):
        return "Gemini ♊"
    elif (month == 6 and day >= 21) or (month == 7 and day <= 22):
        return "Cancer ♋"
    elif (month == 7 and day >= 23) or (month == 8 and day <= 22):
        return "Leo ♌"
    elif (month == 8 and day >= 23) or (month == 9 and day <= 22):
        return "Virgo ♍"
    elif (month == 9 and day >= 23) or (month == 10 and day <= 22):
        return "Libra ♎"
    elif (month == 10 and day >= 23) or (month == 11 and day <= 21):
        return "Scorpio ♏"
    elif (month == 11 and day >= 22) or (month == 12 and day <= 21):
        return "Sagittarius ♐"
    elif (month == 12 and day >= 22) or (month == 1 and day <= 19):
        return "Capricorn ♑"
    elif (month == 1 and day >= 20) or (month == 2 and day <= 18):
        return "Aquarius ♒"
    else:
        return "Pisces ♓"

def process_age_calculation(dob_str: str, target_date_str: str = None) -> dict:
    """
    Calculates exact age breakdown in Years, Months, Days, Weeks, Hours, Minutes, 
    Next Birthday countdown, and Zodiac Sign.
    """
    try:
        dob = datetime.datetime.strptime(dob_str, "%Y-%m-%d").date()
        if target_date_str:
            target = datetime.datetime.strptime(target_date_str, "%Y-%m-%d").date()
        else:
            target = datetime.date.today()

        if dob > target:
            raise ValueError("Date of Birth cannot be in the future relative to target date.")

        # Calculate exact years, months, days delta
        diff = relativedelta(target, dob)
        years = diff.years
        months = diff.months
        days = diff.days

        # Total totals
        total_days = (target - dob).days
        total_weeks = total_days // 7
        remaining_days_in_week = total_days % 7

        total_months = (years * 12) + months
        total_hours = total_days * 24
        total_minutes = total_hours * 60

        # Calculate Next Birthday
        try:
            next_bday = datetime.date(target.year, dob.month, dob.day)
            if next_bday < target:
                next_bday = datetime.date(target.year + 1, dob.month, dob.day)
        except ValueError: # Handle Feb 29 leap year birthday
            next_bday = datetime.date(target.year, 2, 28)
            if next_bday < target:
                next_bday = datetime.date(target.year + 1, 2, 28)

        days_to_next_bday = (next_bday - target).days
        next_bday_weekday = next_bday.strftime("%A")

        zodiac = get_zodiac_sign(dob.day, dob.month)

        return {
            "success": True,
            "dob": dob.strftime("%d %B %Y"),
            "targetDate": target.strftime("%d %B %Y"),
            "ageFormatted": f"{years} Years, {months} Months, {days} Days",
            "years": years,
            "months": months,
            "days": days,
            "totalMonths": total_months,
            "totalWeeks": f"{total_weeks:,} Weeks {remaining_days_in_week} Days",
            "totalDays": f"{total_days:,}",
            "totalHours": f"{total_hours:,}",
            "totalMinutes": f"{total_minutes:,}",
            "nextBirthdayDays": days_to_next_bday,
            "nextBirthdayDayName": next_bday_weekday,
            "zodiac": zodiac
        }
    except Exception as e:
        raise ValueError(f"Age calculation failed: {str(e)}")

import random
from faker import Faker

# Dictionary of supported locales
LOCALES = {
    'US': 'en_US',
    'UK': 'en_GB',
    'CA': 'en_CA',
    'AU': 'en_AU',
    'DE': 'de_DE',
    'FR': 'fr_FR',
    'ES': 'es_ES',
    'IT': 'it_IT'
}

def generate_fake_identity(gender: str = 'random', country: str = 'US', count: int = 1) -> dict:
    """
    Generates realistic fake names based on selected gender and country nationality.
    """
    try:
        locale = LOCALES.get(country.upper(), 'en_US')
        fake = Faker(locale)

        count = max(1, min(50, int(count or 1)))
        gender_clean = (gender or 'random').lower()

        names_list = []

        for _ in range(count):
            if gender_clean == 'male':
                first_name = fake.first_name_male()
                g_label = "Male"
            elif gender_clean == 'female':
                first_name = fake.first_name_female()
                g_label = "Female"
            else:
                if random.choice([True, False]):
                    first_name = fake.first_name_male()
                    g_label = "Male"
                else:
                    first_name = fake.first_name_female()
                    g_label = "Female"

            last_name = fake.last_name()
            full_name = f"{first_name} {last_name}"

            names_list.append({
                "fullName": full_name,
                "firstName": first_name,
                "lastName": last_name,
                "gender": g_label
            })

        main_name = names_list[0]

        return {
            "success": True,
            "fullName": main_name["fullName"],
            "firstName": main_name["firstName"],
            "lastName": main_name["lastName"],
            "gender": main_name["gender"],
            "country": country.upper(),
            "names": names_list
        }
    except Exception as e:
        raise ValueError(f"Name Generation failed: {str(e)}")

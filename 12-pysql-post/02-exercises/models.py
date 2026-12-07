class City:
    def __init__(self, city_id, name, country_code, district, population):
        self.id = int(city_id)
        self.name = name
        self.country_code = country_code
        self.district = district
        self.population = int(population)

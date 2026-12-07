import mysql.connector
from config_local import DB_CONFIG
from models import City


def get_cities(code):
    sql = "SELECT Name, District, Population FROM city WHERE CountryCode = %s ORDER BY Name"
    with mysql.connector.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, (code,))
            return cursor.fetchall()


def insert_city(name, country_code, district, population):
    sql = "INSERT INTO city (Name, CountryCode, District, Population) VALUES (%s, %s, %s, %s)"
    params = (name, country_code, district, population)
    with mysql.connector.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
        connection.commit()


def get_city(city_id):
    sql = "SELECT ID, Name, CountryCode, District, Population FROM city WHERE ID = %s"
    with mysql.connector.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, (city_id,))
            row = cursor.fetchone()
    if row is None:
        return None
    return City(row[0], row[1], row[2], row[3], row[4])


def update_city(city_id, name, country_code, district, population):
    sql = "UPDATE city SET Name = %s, CountryCode = %s, District = %s, Population = %s WHERE ID = %s"
    params = (name, country_code, district, population, city_id)
    with mysql.connector.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
        connection.commit()


def delete_city(city_id):
    sql = "DELETE FROM city WHERE ID = %s"
    params = (city_id,)
    with mysql.connector.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
        connection.commit()

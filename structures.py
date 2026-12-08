import csv

data:list[tuple] = []
cities = {}

with open("enquiries_clean.csv", "r", newline='') as csvfile:
    reader = csv.DictReader(csvfile)

    for row in reader:
        data.append((
            row['enquiry_id'],
            row['name'],
            row['city'],
            row['listing_id'],
            row['budget']
        ))
        city = row['city']
        cities[city] = cities.get(city, 0) + 1

print(data)
print(cities)
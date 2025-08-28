import json

# Replace 'data.json' with your JSON file path
with open('./data/tensionboardapp2-locations.json', 'r') as f:
    data = json.load(f)

print(data)

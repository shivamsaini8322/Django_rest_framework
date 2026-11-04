#bike car and vehicle 
class Vehicle:
    def __init__(self, brand, model):
        self.brand = brand
        self.model = model

    def display_details(self):
        print(self.brand, self.model)


class Car(Vehicle):
    def __init__(self, brand, model, doors):
        super().__init__(brand, model)
        self.doors = doors

    def display_details(self):
        print("Car:", self.brand, self.model, "Doors:", self.doors)


class Bike(Vehicle):
    def __init__(self, brand, model, cc):
        super().__init__(brand, model)
        self.cc = cc

    def display_details(self):
        print("Bike:", self.brand, self.model, "CC:", self.cc)


vehicles = [
    Car("Toyota", "Camry", 4),
    Bike("Honda", "Shine", 125)
]

for v in vehicles:
    v.display_details()
    
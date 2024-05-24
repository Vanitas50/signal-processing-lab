class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2*self.width + 2*self.height

mein_rechteck = Rectangle(2,4)
mein_rechteck.perimeter()


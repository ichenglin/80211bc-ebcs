class Coordinate:
    def __init__(self, latitude: float, longitude: float, accuracy: float):
        self.latitude  = latitude
        self.longitude = longitude
        self.accuracy  = accuracy

    def __str__(self):
        return f"(lat={self.latitude}, lng={self.longitude}, accuracy={self.accuracy})"

    def __repr__(self):
        return self.__str__()

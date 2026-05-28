from influxdb_client import InfluxDBClient, Point

class InfluxConnection:
    def __init__(self):
        self.client = InfluxDBClient(
            url="http://localhost:8086",
            token="MYTOKEN",
            org="MYORG"
        )

    def write(self, bucket, point: Point):
        write_api = self.client.write_api()
        write_api.write(bucket=bucket, record=point)

# main/models.py
from django.db import models
class Department(models.Model):
    dept_id = models.AutoField(primary_key=True)
    dept_name = models.CharField(max_length=100)
    hod_name = models.CharField(max_length=100, null=True)

    class Meta:
        managed = False
        db_table = 'department'


    def __str__(self):
        return self.dept_name


class Student(models.Model):
    student_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    email = models.CharField(max_length=200)
    password = models.CharField(max_length=255, null=True)

    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True)

    phone = models.CharField(max_length=15, null=True)
    dob = models.DateField(null=True)
    gender = models.CharField(max_length=10, null=True)
    address = models.CharField(max_length=255, null=True)
    city = models.CharField(max_length=100, null=True)
    state = models.CharField(max_length=100, null=True)
    pin_code = models.CharField(max_length=10, null=True)

    class Meta:
        managed = False
        db_table = 'student'



class State(models.Model):
    state_id = models.AutoField(primary_key=True)
    state_name = models.CharField(max_length=100)
    state_description = models.CharField(max_length=255, null=True)

    class Meta:
        managed = False
        db_table = 'state'

    def __str__(self):
        return self.state_name


class Destination(models.Model):
    destination_id = models.AutoField(primary_key=True)
    destination_name = models.CharField(max_length=120)
    state = models.ForeignKey(State, db_column='state_id', on_delete=models.RESTRICT)
    description = models.CharField(max_length=255, null=True)

    class Meta:
        managed = False
        db_table = 'destination'

    def __str__(self):
        return self.destination_name


class TravelPackage(models.Model):
    package_id = models.AutoField(primary_key=True)
    package_name = models.CharField(max_length=150)
    duration_days = models.IntegerField()
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField(null=True)
    end_date = models.DateField(null=True)
    seats_available = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'travel_package'

    def __str__(self):
        return self.package_name


class PackageDestination(models.Model):
    pd_id = models.AutoField(primary_key=True)
    package = models.ForeignKey(TravelPackage, db_column='package_id', on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, db_column='destination_id', on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'package_destination'


class Activity(models.Model):
    activity_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    cost = models.DecimalField(max_digits=8, decimal_places=2)
    duration = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'activity'


class PackageActivity(models.Model):
    pa_id = models.AutoField(primary_key=True)
    package = models.ForeignKey(TravelPackage, db_column='package_id', on_delete=models.CASCADE)
    activity = models.ForeignKey(Activity, db_column='activity_id', on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'package_activity'


class Hotel(models.Model):
    hotel_id = models.AutoField(primary_key=True)
    hotel_name = models.CharField(max_length=150)
    address = models.CharField(max_length=255, null=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, null=True)

    class Meta:
        managed = False
        db_table = 'hotel'


class Accommodation(models.Model):
    accommodation_id = models.AutoField(primary_key=True)
    hotel = models.ForeignKey(Hotel, db_column='hotel_id', on_delete=models.CASCADE)
    room_type = models.CharField(max_length=80)
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'accommodation'


class AccommodationPackage(models.Model):
    ID = models.IntegerField(primary_key=True)
    accommodation_id = models.IntegerField(db_column='Accommodation_ID')
    package_id = models.IntegerField(db_column='Package_ID')

    class Meta:
        managed = False
        db_table = 'AccommodationPackage'


class Itinerary(models.Model):
    itinerary_id = models.AutoField(primary_key=True)
    package = models.ForeignKey(TravelPackage, db_column='package_id', on_delete=models.CASCADE)
    day_number = models.IntegerField()
    activity = models.CharField(max_length=255)
    place_visited = models.CharField(max_length=150)

    class Meta:
        managed = False
        db_table = 'itinerary'


class BookingPackage(models.Model):
    booking_id = models.AutoField(primary_key=True)
    booking_date = models.DateField(null=True)
    status = models.CharField(max_length=50, null=True)
    booking_type = models.CharField(max_length=50, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    student = models.ForeignKey(Student, db_column='student_id', null=True, on_delete=models.SET_NULL)
    package = models.ForeignKey(TravelPackage, db_column='package_id', null=True, on_delete=models.SET_NULL)

    class Meta:
        managed = False
        db_table = 'booking_package'

    def __str__(self):
        return f'Booking {self.booking_id}'


class SeatAllocation(models.Model):
    sa_id = models.AutoField(primary_key=True)
    booking = models.ForeignKey(BookingPackage, db_column='booking_id', on_delete=models.CASCADE)
    seat_no = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'seat_allocation'


class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    booking = models.ForeignKey(BookingPackage, db_column='booking_id', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(null=True)
    mode = models.CharField(max_length=30, null=True)
    transaction_status = models.CharField(max_length=50, null=True)

    class Meta:
        managed = False
        db_table = 'payment'


# Optional: add Review and Complaint tables managed by Django (new tables).
class Review(models.Model):
    id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    package = models.ForeignKey(TravelPackage, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comments = models.CharField(max_length=500, null=True)
    created = models.DateField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'review'   # Django will create this table if not present (managed True)

class Complaint(models.Model):
    id = models.AutoField(primary_key=True)
    booking = models.ForeignKey(BookingPackage, on_delete=models.CASCADE)
    issue = models.CharField(max_length=500)
    created = models.DateField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'complaint'

    def __str__(self):
        return f"Complaint {self.id} - {self.booking}"

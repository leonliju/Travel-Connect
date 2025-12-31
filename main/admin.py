from django.contrib import admin
from .models import (
    Department,
    Student,
    State,
    Destination,
    TravelPackage,
    PackageDestination,
    Activity,
    PackageActivity,
    Hotel,
    Accommodation,
    AccommodationPackage,
    Itinerary,
    BookingPackage,
    SeatAllocation,
    Payment,
    Review
    
    
)

# Register only valid models
admin.site.register(Department)
admin.site.register(Student)
admin.site.register(State)
admin.site.register(Destination)
admin.site.register(TravelPackage)
admin.site.register(PackageDestination)
admin.site.register(Activity)
admin.site.register(PackageActivity)
admin.site.register(Hotel)
admin.site.register(Accommodation)
admin.site.register(AccommodationPackage)
admin.site.register(Itinerary)
admin.site.register(BookingPackage)
admin.site.register(SeatAllocation)
admin.site.register(Payment)
admin.site.register(Review)


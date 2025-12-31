# main/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password

from .models import (Department, Student, TravelPackage, Destination,
                     PackageDestination, Itinerary, Accommodation, Hotel,
                     BookingPackage, Payment, PackageActivity, Activity,
                     Review, Complaint)

# HOME / WELCOME
def home(request):
    return render(request, 'home.html')


# SIGNUP: insert into existing student table
def signup(request):
    departments = Department.objects.all()

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        phone = request.POST.get("phone")
        dob = request.POST.get("dob")
        gender = request.POST.get("gender")
        department_id = request.POST.get("department")
        address = request.POST.get("address")
        city = request.POST.get("city")
        state = request.POST.get("state")
        pin_code = request.POST.get("pin_code")

        # get department object
        department = Department.objects.get(dept_id=department_id)

        # create student
        Student.objects.create(
            name=name,
            email=email,
            password=password,
            phone=phone,
            dob=dob,
            gender=gender,
            department=department,
            address=address,
            city=city,
            state=state,
            pin_code=pin_code
        )

        # redirect to login after signup
        return redirect("login")

    # GET request
    return render(request, "signup.html", {
        "departments": departments
    })


# LOGIN
def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            student = Student.objects.get(email=email)
        except Student.DoesNotExist:
            return render(request, "login.html", {"error": "Invalid email"})

        if student.password == password:
            request.session["student_id"] = student.student_id
            return redirect("dashboard")
        else:
            return render(request, "login.html", {"error": "Incorrect password"})

    return render(request, "login.html")


# DASHBOARD
def dashboard(request):
    sid = request.session.get('student_id')
    if not sid:
        return redirect('login')
    student = get_object_or_404(Student, student_id=sid)
    
    # Get statistics for dashboard
    total_bookings = BookingPackage.objects.filter(student=student).count()
    active_bookings = BookingPackage.objects.filter(student=student, status='Confirmed').count()
    packages_count = TravelPackage.objects.count()
    reviews_count = Review.objects.filter(student=student).count()
    
    return render(request, 'dashboard.html', {
        'student': student,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'packages_count': packages_count,
        'reviews_count': reviews_count
    })


# LIST PACKAGES
def packages(request):
    pkgs = TravelPackage.objects.all()
    # For convenience, get first destination names via join
    pkg_dest_map = {}
    for p in pkgs:
        pd = PackageDestination.objects.filter(package=p).select_related('destination').first()
        pkg_dest_map[p.package_id] = pd.destination if pd else None
    return render(request, 'packages.html', {'packages': pkgs, 'pkg_dest_map': pkg_dest_map})


# PACKAGE DETAIL
def package_detail(request, package_id):
    p = get_object_or_404(TravelPackage, package_id=package_id)
    destinations = PackageDestination.objects.filter(package=p).select_related('destination')
    itinerary = Itinerary.objects.filter(package=p).order_by('day_number')
    accom_links = Accommodation.objects.raw(
        'SELECT a.* FROM accommodation a JOIN AccommodationPackage ap ON a.accommodation_id = ap.Accommodation_ID WHERE ap.Package_ID = %s',
        [package_id]
    )
    activities = Activity.objects.raw(
        'SELECT act.* FROM activity act JOIN package_activity pa ON act.activity_id = pa.activity_id WHERE pa.package_id = %s',
        [package_id]
    )
    return render(request, 'package_detail.html', {
        'package': p,
        'destinations': destinations,
        'itinerary': itinerary,
        'accommodations': accom_links,
        'activities': activities
    })


# BOOK PACKAGE -> create booking record and redirect to payment
def book_package(request, package_id):
    sid = request.session.get('student_id')
    if not sid:
        return redirect('login')
    student = get_object_or_404(Student, student_id=sid)
    p = get_object_or_404(TravelPackage, package_id=package_id)

    # Create booking (booking_date = today)
    bp = BookingPackage(
        booking_date=timezone.now().date(),
        status='Pending',
        booking_type='Individual',
        total_amount=p.cost,
        student=student,
        package=p
    )
    bp.save()
    return redirect('payment', booking_id=bp.booking_id)


# PROFILE
def profile(request):
    student_id = request.session.get("student_id")
    if not student_id:
        return redirect('login')
    
    student = get_object_or_404(Student, student_id=student_id)
    return render(request, "profile.html", {"student": student})


# PAYMENT: show booking and handle payment (creates payment record, confirms booking)
def payment(request, booking_id):
    booking = get_object_or_404(BookingPackage, booking_id=booking_id)
    final = booking.total_amount
    if request.method == 'POST':
        pay_mode = request.POST.get('mode', 'Online')
        # create payment record
        pay = Payment(booking=booking, amount=final, payment_date=timezone.now().date(), mode=pay_mode, transaction_status='Success')
        pay.save()
        booking.status = 'Confirmed'
        booking.save()
        return redirect('payment_success', booking_id=booking.booking_id)
    return render(request, 'payment.html', {'booking': booking, 'final': final})


def payment_success(request, booking_id):
    booking = get_object_or_404(BookingPackage, booking_id=booking_id)
    return render(request, 'payment_success.html', {'booking': booking})


# MY BOOKINGS
def bookings(request):
    sid = request.session.get('student_id')
    if not sid:
        return redirect('login')
    student = get_object_or_404(Student, student_id=sid)
    my_bookings = BookingPackage.objects.filter(student=student).select_related('package')
    return render(request, 'bookings.html', {'bookings': my_bookings})


# CANCEL BOOKING - NEW FUNCTION
def cancel_booking(request, booking_id):
    """
    Cancel a booking and update the package seats
    """
    sid = request.session.get('student_id')
    if not sid:
        return redirect('login')
    
    # Get the booking
    booking = get_object_or_404(BookingPackage, booking_id=booking_id)
    
    # Check if the booking belongs to the current user
    if booking.student.student_id != sid:
        messages.error(request, 'You do not have permission to cancel this booking.')
        return redirect('bookings')
    
    # Check if booking is already cancelled
    if booking.status == 'Cancelled':
        messages.warning(request, 'This booking is already cancelled.')
        return redirect('bookings')
    
    if request.method == 'POST':
        # Update booking status to Cancelled
        booking.status = 'Cancelled'
        booking.save()
        
        # Increase available seats in the package
        package = booking.package
        package.seats_available += 1
        package.save()
        
        messages.success(request, f'Booking #{booking_id} has been successfully cancelled.')
        return redirect('bookings')
    
    return redirect('bookings')


# REVIEW: select package to review then write review
def review_select(request):
    sid = request.session.get('student_id')
    if not sid:
        return redirect('login')
    student = get_object_or_404(Student, student_id=sid)
    # packages student has bookings for
    packages = TravelPackage.objects.raw('''
        SELECT DISTINCT tp.* FROM travel_package tp
        JOIN booking_package bp ON tp.package_id = bp.package_id
        WHERE bp.student_id = %s
    ''', [sid])
    return render(request, 'review_select.html', {'packages': packages})


def write_review(request, package_id):
    sid = request.session.get('student_id')
    if not sid:
        return redirect('login')

    student = get_object_or_404(Student, student_id=sid)
    p = get_object_or_404(TravelPackage, package_id=package_id)

    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')

        Review.objects.create(
            student=student,
            package=p,
            rating=rating,
            comments=comment
        )

        return redirect('review_success')

    return render(request, 'write_review.html', {'package': p})


def review_success(request):
    return render(request, 'review_success.html')


# COMPLAINT
def complaint(request, booking_id):
    booking = get_object_or_404(BookingPackage, booking_id=booking_id)

    if request.method == "POST":
        issue = request.POST.get("issue")

        Complaint.objects.create(
            booking=booking,
            issue=issue,
        )

        return redirect('complaint_success')

    return render(request, 'complaint.html', {'booking': booking})


def complaint_success(request):
    return render(request, 'complaint_success.html')


# LOGOUT
def logout_view(request):
    request.session.flush()
    return redirect('home')
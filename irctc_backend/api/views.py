import json

from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

from .models import Train, Booking


def parse_body(request):
    
    try:
        return json.loads(request.body.decode("utf-8"))
    except Exception:
        return {}


def get_available_seats(train, journey_date, class_type):

    bookings = Booking.objects.filter(
        train=train,
        journey_date=journey_date,
        class_type=class_type,
        status="CONFIRMED",
    )

    booked = 0
    for b in bookings:
        try:
            passengers = json.loads(b.passengers_json)
            booked += len(passengers)
        except Exception:
            pass

    return max(train.total_seats - booked, 0)


@csrf_exempt
def signup(request):
    if request.method != "POST":
        return JsonResponse({"message": "Only POST allowed"}, status=405)

    data = parse_body(request)
    username = data.get("username")
    password = data.get("password")

    user = User.objects.create_user(username=username, password=password)
    return JsonResponse(
        {"message": "Signup successful", "user_id": user.id}, status=201
    )


@csrf_exempt
def login(request):
    if request.method != "POST":
        return JsonResponse({"message": "Only POST allowed"}, status=405)

    data = parse_body(request)
    username = data.get("username")
    password = data.get("password")

    user = authenticate(username=username, password=password)

    return JsonResponse(
        {
            "message": "Login successful",
            "user": {
                "id": user.id,
                "username": user.username,
                "is_admin": user.is_staff,
            },
        }
    )



@csrf_exempt
def add_train(request):
    if request.method != "POST":
        return JsonResponse({"message": "Only POST allowed"}, status=405)

    data = parse_body(request)

    train_number = data.get("train_number")
    name = data.get("name")
    source = data.get("source")
    destination = data.get("destination")
    departure_time = data.get("departure_time")
    arrival_time = data.get("arrival_time")
    total_seats = data.get("total_seats", 100)

    if not all(
        [train_number, name, source, destination, departure_time, arrival_time]
    ):
        return JsonResponse({"message": "Missing required fields"}, status=400)

    train = Train.objects.create(
        train_number=train_number,
        name=name,
        source=source,
        destination=destination,
        departure_time=departure_time,
        arrival_time=arrival_time,
        total_seats=total_seats,
    )

    return JsonResponse(
        {"message": "Train added", "train_id": train.id}, status=201
    )


def search_trains(request):
    if request.method != "GET":
        return JsonResponse({"message": "Only GET allowed"}, status=405)

    source = request.GET.get("source")
    destination = request.GET.get("destination")

    trains = Train.objects.filter(
        source__iexact=source,
        destination__iexact=destination,
    )

    result = []
    for t in trains:
        result.append(
            {
                "id": t.id,
                "train_number": t.train_number,
                "name": t.name,
                "source": t.source,
                "destination": t.destination,
                "departure_time": t.departure_time,
                "arrival_time": t.arrival_time,
                "total_seats": t.total_seats,
            }
        )

    return JsonResponse({"trains": result})


def check_availability(request, train_id):
    if request.method != "GET":
        return JsonResponse({"message": "Only GET allowed"}, status=405)

    class_type = request.GET.get("class_type", "SL")
    quota = request.GET.get("quota", "GN")

    try:
        train = Train.objects.get(id=train_id)
    except Train.DoesNotExist:
        return JsonResponse({"message": "Train not found"}, status=404)


    return JsonResponse(
        {
            "train_id": train_id,
            "class_type": class_type,
            "quota": quota,
        }
    )


@csrf_exempt
def create_booking(request):
    if request.method != "POST":
        return JsonResponse({"message": "Only POST allowed"}, status=405)

    data = parse_body(request)

    user_id = data.get("user_id")
    train_id = data.get("train_id")
    journey_date = data.get("journey_date")
    class_type = data.get("class_type")
    quota = data.get("quota")
    passengers = data.get("passengers", [])

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return JsonResponse({"message": "User not found"}, status=404)

    try:
        train = Train.objects.get(id=train_id)
    except Train.DoesNotExist:
        return JsonResponse({"message": "Train not found"}, status=404)

    booking = Booking.objects.create(
        user=user,
        train=train,
        journey_date=journey_date,
        class_type=class_type,
        quota=quota,
        passengers_json=json.dumps(passengers),
        status="CONFIRMED",
    )

    return JsonResponse(
        {
            "message": "Booking confirmed",
            "booking_id": booking.id,
        },
        status=201,
    )


@csrf_exempt
def cancel_booking(request, booking_id):
    if request.method != "POST":
        return JsonResponse({"message": "Only POST allowed"}, status=405)

    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        return JsonResponse({"message": "Booking not found"}, status=404)

    booking.status = "CANCELLED" 
    booking.save()

    return JsonResponse({"message": "Booking cancelled"})




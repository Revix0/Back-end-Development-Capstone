
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.contrib.auth.hashers import make_password

from concert.forms import LoginForm, SignUpForm
from concert.models import Concert, ConcertAttending
import requests as req


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
    else:
        form = SignUpForm()

    return render(request, "signup.html", {"form": form})


def index(request):
    return render(request, "index.html")


def songs(request):
    songs = req.get(
        "https://raw.githubusercontent.com/captainfedoraskillup/private-get-songs/main/backend/data/songs.json"
    ).json()

    return render(request, "songs.html", {"songs": songs})


def photos(request):
    photos = req.get(
        "https://raw.githubusercontent.com/captainfedoraskillup/private-get-pictures/main/backend/data/pictures.json"
    ).json()

    return render(request, "photos.html", {"photos": photos})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
    else:
        form = LoginForm()

    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))

def concerts(request):
    concert_list = Concert.objects.all()
    concerts = []

    for concert in concert_list:
        status = "-"

        if request.user.is_authenticated:
            attendance = ConcertAttending.objects.filter(
                concert=concert,
                user=request.user
            ).first()

            if attendance:
                status = attendance.attending

        concerts.append({
            "concert": concert,
            "status": status
        })

    return render(request, "concerts.html", {
        "concerts": concerts
    })

def concert_detail(request, id):
    if request.user.is_authenticated:
        obj = Concert.objects.get(pk=id)
        try:
            status = obj.attendee.filter(user=request.user).first().attending
        except:
            status = "-"

        return render(
            request,
            "concert_detail.html",
            {
                "concert_details": obj,
                "status": status,
                "attending_choices": ConcertAttending.AttendingChoices.choices,
            },
        )
    else:
        return HttpResponseRedirect(reverse("login"))


def concert_attendee(request):
    if request.user.is_authenticated:
        if request.method == "POST":
            concert_id = request.POST.get("concert_id")
            attendee_status = request.POST.get("attendee_choice")

            concert_attendee_object = ConcertAttending.objects.filter(
                concert_id=concert_id, user=request.user
            ).first()

            if concert_attendee_object:
                concert_attendee_object.attending = attendee_status
                concert_attendee_object.save()
            else:
                ConcertAttending.objects.create(
                    concert_id=concert_id,
                    user=request.user,
                    attending=attendee_status,
                )

        return HttpResponseRedirect(reverse("concerts"))
    else:
        return HttpResponseRedirect(reverse("index"))

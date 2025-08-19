# main/urls.py
from django.urls import path
from . import views

app_name = "main"   # ← IMPORTANT

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about_us_page, name="about"),
    path("contact/", views.contact, name="contact"),
    path("gallery/", views.gallery, name="gallery"),
    path("career/", views.career, name="career"),
    path("career/<slug:slug>/", views.career_detail, name="career_detail"),
    path("courses/", views.courses, name="courses"),

    # actions
    path("callback/", views.request_callback, name="request_callback"),
    path("subscribe/", views.subscribe, name="subscribe"),
]

# main/views.py
from urllib.parse import urlencode

from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.urls import reverse

from .forms import CallbackRequestForm

from .models import (
    # Home / About
    Course, Testimonial, AboutSection, AboutPage, TeamMember, WhyPoint, NewsletterSubscriber,
    # Gallery
    GalleryImage, GalleryCategory,
    # Careers
    Job, JobType, CareerPerk, CareerFAQ,
    # Site-wide settings
    SiteConfig,
    # /courses separate
    CoursesPage, CoursePageItem,
)

# Optional Department import
USE_DEPARTMENT_MODEL = False
try:
    from .models import Department
    USE_DEPARTMENT_MODEL = True
except Exception:  # defensive
    Department = None


def _choice_values(textchoices):
    return {c[0] for c in textchoices.choices}


# ---------- Home ----------
def home(request):
    courses = Course.objects.all().only("id", "title", "description", "image", "is_featured", "created_at")
    testimonials = (
        Testimonial.objects.filter(is_active=True)
        .only("id", "name", "quote", "image", "created_at", "is_active")
        .order_by("-created_at")[:6]
    )
    about = (
        AboutSection.objects.filter(is_active=True)
        .only(
            "id",
            "is_active",
            "title_prefix",
            "headline_line1",
            "headline_line2",
            "subtext",
            "primary_image",
            "secondary_image",
            "extra_image",
            "metric_value",
            "metric_label",
            "cta_text",
            "cta_url",
            "created_at",
        )
        .order_by("-created_at")
        .first()
    )
    return render(request, "main/home.html", {"courses": courses, "testimonials": testimonials, "about": about})


def about_us_page(request):
    about = (
        AboutPage.objects.filter(is_active=True)
        .prefetch_related("bullets")
        .order_by("-created_at")
        .first()
    )
    team_members = (
        TeamMember.objects.filter(is_active=True)
        .order_by("order")
        .only("id", "name", "role", "photo", "order", "is_active")
    )
    why_points = (
        WhyPoint.objects.filter(is_active=True)
        .order_by("order")
        .only("id", "title", "description", "icon_emoji", "order", "is_active")
    )
    return render(
        request,
        "main/about.html",
        {
            "about": about,
            "bullets": about.bullets.all() if about else [],
            "team_members": team_members,
            "why_points": why_points,
        },
    )


def contact(request):
    return render(request, "main/contact.html")


# ---------- Careers ----------
def career(request):
    q = (request.GET.get("q") or "").strip()
    raw_department = (request.GET.get("department") or "").strip()
    jtype = (request.GET.get("type") or "").strip()

    valid_types = _choice_values(JobType)
    jobs = Job.objects.filter(is_active=True).select_related("department")

    if q:
        jobs = jobs.filter(
            Q(title__icontains=q)
            | Q(short_description__icontains=q)
            | Q(description__icontains=q)
            | Q(responsibilities__icontains=q)
            | Q(requirements__icontains=q)
        )

    if USE_DEPARTMENT_MODEL and Department is not None:
        if raw_department:
            jobs = jobs.filter(department__slug=raw_department)
        departments = list(
            Department.objects.filter(is_active=True)
            .order_by("order", "name")
            .values_list("slug", "name")
        )
        department_value_for_ctx = raw_department
    else:
        departments, department_value_for_ctx = [], ""

    if jtype and jtype in valid_types:
        jobs = jobs.filter(type=jtype)
    types = list(JobType.choices)

    jobs = jobs.order_by("-posted_at", "-created_at")
    page_obj = Paginator(jobs, 12).get_page(request.GET.get("page"))

    perks = CareerPerk.objects.filter(is_active=True).order_by("order", "id")
    faqs = CareerFAQ.objects.filter(is_active=True).order_by("order", "id")

    settings = SiteConfig.get_solo()
    qp = urlencode(
        {k: v for k, v in {
            "q": q or None,
            "department": department_value_for_ctx or None,
            "type": (jtype if jtype in valid_types else "") or None,
        }.items() if v}
    )

    return render(
        request,
        "main/career.html",
        {
            "jobs": page_obj.object_list,
            "page_obj": page_obj,
            "q": q,
            "department": department_value_for_ctx,
            "type": jtype if jtype in valid_types else "",
            "departments": departments,
            "types": types,
            "perks": perks,
            "faqs": faqs,
            "single_location": settings.single_location_name,
            "careers_email": settings.careers_email or "careers@natyaarts.com",
            "qp": qp,
        },
    )


def career_detail(request, slug):
    job = get_object_or_404(Job, slug=slug, is_active=True)
    more_jobs = Job.objects.filter(is_active=True).exclude(pk=job.pk).order_by("-posted_at", "-created_at")[:6]
    settings = SiteConfig.get_solo()
    return render(
        request,
        "main/career_detail.html",
        {
            "job": job,
            "more_jobs": more_jobs,
            "single_location": settings.single_location_name,
            "careers_email": settings.careers_email or "careers@natyaarts.com",
        },
    )


# ---------- /courses (SEPARATE; no fallback to Home Course) ----------
def courses(request):
    page = (
        CoursesPage.objects.filter(is_active=True)
        .only("title_prefix", "headline", "subheading", "hero_image", "cta_text", "cta_url")
        .order_by("-created_at")
        .first()
    )

    items = list(
        CoursePageItem.objects.filter(is_active=True)
        .order_by("-is_featured", "order", "title")
        .only("id", "title", "short_description", "description", "image", "level", "duration", "price", "apply_url", "slug")
    )

    return render(request, "main/courses.html", {"page": page, "items": items})


# ---------- Gallery ----------
def gallery(request):
    cat = (request.GET.get("cat") or "").strip()
    q = (request.GET.get("q") or "").strip()

    images = GalleryImage.objects.all()
    valid_categories = _choice_values(GalleryCategory)

    if cat and cat in valid_categories:
        images = images.filter(category=cat)
    if q:
        images = images.filter(Q(title__icontains=q) | Q(caption__icontains=q) | Q(tags__icontains=q))

    images = images.order_by("-is_featured", "order", "-created_at")
    page_obj = Paginator(images, 12).get_page(request.GET.get("page"))
    categories = list(GalleryCategory.choices)

    return render(
        request,
        "main/gallery.html",
        {
            "page_obj": page_obj,
            "images": page_obj.object_list,
            "categories": categories,
            "cat_active": cat if cat in valid_categories else "",
            "q": q,
        },
    )


# ---------- Actions ----------
def request_callback(request):
    if request.method == "POST":
        form = CallbackRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! We’ve received your request. We’ll call you soon.")
        else:
            err = next(iter(form.errors.values()))[0]
            messages.error(request, err)
    return redirect(reverse("main:home") + "#callback")  # ← namespaced


def subscribe(request):
    if request.method != "POST":
        return redirect(request.META.get("HTTP_REFERER", reverse("main:home")))  # ← namespaced

    raw_email = (request.POST.get("email") or "").strip()
    if not raw_email:
        messages.error(request, "Please enter your email.")
        return redirect(request.META.get("HTTP_REFERER", reverse("main:home")))  # ← namespaced

    try:
        validate_email(raw_email)
    except ValidationError:
        messages.error(request, "That email address looks invalid.")
        return redirect(request.META.get("HTTP_REFERER", reverse("main:home")))  # ← namespaced

    email = raw_email.lower()
    existing = NewsletterSubscriber.objects.filter(email__iexact=email).first()
    if existing:
        messages.info(request, "You’re already on the list.")
        return redirect(request.META.get("HTTP_REFERER", reverse("main:home")))  # ← namespaced

    try:
        with transaction.atomic():
            NewsletterSubscriber.objects.create(email=email)
        messages.success(request, "Thanks! You’re subscribed. 🎉")
    except IntegrityError:
        messages.info(request, "You’re already on the list.")

    return redirect(request.META.get("HTTP_REFERER", reverse("main:home")))  # ← namespaced

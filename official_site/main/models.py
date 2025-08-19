from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils.text import slugify
from django.core.exceptions import ValidationError

# =========================
#  HOME: Courses & Testimonials (HOME ONLY)
# =========================
class Course(models.Model):
    """Used on the HOME page only."""
    title = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='courses/')
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    quote = models.TextField()
    image = models.ImageField(upload_to='testimonials/')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.quote[:30]}"


# =========================
#  HOME PAGE ABOUT (used in home.html)
# =========================
class AboutSection(models.Model):
    is_active = models.BooleanField(default=True)
    title_prefix = models.CharField(max_length=60, default="About Company")
    headline_line1 = models.CharField(max_length=120, default="Creating Inspiring Spaces")
    headline_line2 = models.CharField(max_length=120, default="Discover Premier Interior Design Experts")
    subtext = models.TextField(blank=True)

    primary_image = models.ImageField(upload_to='about/', help_text="Large center image")
    secondary_image = models.ImageField(upload_to='about/', help_text="Bottom-left image")
    extra_image = models.ImageField(upload_to='about/', blank=True, null=True)

    metric_value = models.CharField(max_length=10, default="70%")
    metric_label = models.CharField(max_length=80, default="Happy Customers")

    cta_text = models.CharField(max_length=40, default="Read More")
    cta_url = models.URLField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "About Section (Home)"
        verbose_name_plural = "About Sections (Home)"
        ordering = ['-created_at']

    def __str__(self):
        return f"About Section - {self.headline_line1[:30]}"


class AboutBullet(models.Model):
    about = models.ForeignKey(AboutSection, on_delete=models.CASCADE, related_name="bullets")
    text = models.CharField(max_length=140)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.text


# =========================
#  DEDICATED ABOUT PAGE (/about/)
# =========================
class AboutPage(models.Model):
    is_active = models.BooleanField(default=True)

    title_prefix = models.CharField(max_length=60, default="ABOUT COMPANY")
    headline_line1 = models.CharField(max_length=120, default="Creating Inspiring Spaces")
    headline_line2 = models.CharField(max_length=120, default="Discover Premier Interior Design Experts")
    description = models.TextField(blank=True)

    primary_image = models.ImageField(upload_to='about_page/')
    secondary_image = models.ImageField(upload_to='about_page/')
    extra_image = models.ImageField(upload_to='about_page/', blank=True, null=True)

    metric_value = models.CharField(max_length=20, default="70%")
    metric_label = models.CharField(max_length=100, default="Happy Customers")

    cta_text = models.CharField(max_length=40, default="Read More")
    cta_url = models.URLField(blank=True, null=True)

    wide_image = models.ImageField(upload_to='about_page/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "About Page"
        verbose_name_plural = "About Page Entries"
        ordering = ['-created_at']

    def __str__(self):
        return f"About Page - {self.headline_line1[:28]}..."


class AboutPageBullet(models.Model):
    about_page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name="bullets")
    text = models.CharField(max_length=140)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.text


class TeamMember(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    photo = models.ImageField(upload_to='team/')
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class WhyPoint(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    icon_emoji = models.CharField(max_length=4, blank=True, help_text="Optional emoji like 🚚, 🏆, 💯")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Why Choose Us Point"
        verbose_name_plural = "Why Choose Us Points"

    def __str__(self):
        return self.title


# =========================
#  Contact & Newsletter
# =========================
class CallbackRequest(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    preferred_time = models.CharField(max_length=40, blank=True)
    interest = models.CharField(max_length=200, blank=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.phone})"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email


# =========================
#  Gallery
# =========================
class GalleryCategory(models.TextChoices):
    DANCE = "dance", "Dance"
    MUSIC = "music", "Music"
    EVENTS = "events", "Events"
    WORKSHOPS = "workshops", "Workshops"
    BTS = "bts", "Behind the Scenes"
    OTHER = "other", "Other"


class GalleryImage(models.Model):
    title = models.CharField(max_length=140, blank=True)
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=200, blank=True)
    alt_text = models.CharField(max_length=140, blank=True)
    category = models.CharField(max_length=30, choices=GalleryCategory.choices, default=GalleryCategory.OTHER)
    tags = models.CharField(max_length=180, blank=True, help_text="Comma-separated tags (optional)")
    event_date = models.DateField(blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]
        indexes = [
            models.Index(fields=["category"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["is_featured"]),
            models.Index(fields=["order"]),
        ]

    def __str__(self):
        return self.title or f"Image {self.pk}"

    @property
    def alt(self):
        return self.alt_text or self.title or self.caption or "Gallery image"


# =========================
#  Site-wide Settings (Singleton)
# =========================
class SiteConfig(models.Model):
    site_name = models.CharField(max_length=120, default="Natyaarts")
    single_location_name = models.CharField(max_length=120, default="Kochi", help_text="Your only branch / city name. Shown on Careers etc.")
    careers_email = models.EmailField(blank=True, help_text="Optional careers contact email. If blank, templates use a default address.")
    address_text = models.TextField(blank=True, help_text="Optional address block for contact page")
    map_url = models.URLField(blank=True, help_text="Optional Google Maps link")

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site Settings"

    @classmethod
    def get_solo(cls):
        obj = cls.objects.first()
        if obj:
            return obj
        return cls.objects.create()


# =========================
#  Careers
# =========================
class Department(models.Model):
    """Admin-managed departments."""
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, help_text="Used in filters/URLs")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:120]
            candidate = base
            i = 1
            while Department.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                suffix = f"-{i}"
                candidate = base[: (120 - len(suffix))] + suffix
                i += 1
            self.slug = candidate
        super().save(*args, **kwargs)


class JobType(models.TextChoices):
    FULLTIME = "fulltime", "Full-time"
    PARTTIME = "parttime", "Part-time"
    CONTRACT = "contract", "Contract"
    INTERNSHIP = "internship", "Internship"


class Job(models.Model):
    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, help_text="Auto-filled from title if left blank")

    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="jobs")

    location_override = models.CharField(max_length=120, blank=True, help_text="Leave blank to show SiteConfig.single_location_name")

    type = models.CharField("Job type", max_length=20, choices=JobType.choices, db_index=True, default=JobType.FULLTIME)

    short_description = models.CharField(max_length=240, help_text="One-liner used in the listing")
    description = models.TextField(blank=True, help_text="Full role description / about the team")
    responsibilities = models.TextField(blank=True, help_text="Bullet list or paragraphs")
    requirements = models.TextField(blank=True, help_text="Bullet list or paragraphs")

    apply_url = models.URLField(blank=True, null=True, help_text="Optional external apply URL. If blank, template uses careers email")

    is_active = models.BooleanField(default=True, help_text="Hide from the careers page without deleting")
    posted_at = models.DateField(help_text="Public posting date")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-posted_at", "-created_at"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["posted_at"]),
            models.Index(fields=["type"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:150]
            candidate = base
            i = 1
            while Job.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                suffix = f"-{i}"
                candidate = base[: (150 - len(suffix))] + suffix
                i += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        try:
            return reverse("main:career_detail", kwargs={"slug": self.slug})
        except Exception:
            return "#"

    @property
    def display_location(self):
        if self.location_override:
            return self.location_override
        return SiteConfig.get_solo().single_location_name


class CareerPerk(models.Model):
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    icon = models.CharField(max_length=8, blank=True, help_text="Emoji like 🎓, 🧘, 🌱")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class CareerFAQ(models.Model):
    question = models.CharField(max_length=200)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.question


# =========================
#  /courses SEPARATE MODELS
# =========================
class CourseLevel(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"


class CoursesPage(models.Model):
    """Hero/copy for /courses/. Keep one active row."""
    is_active = models.BooleanField(default=True)
    title_prefix = models.CharField(max_length=60, default="OUR COURSES")
    headline = models.CharField(max_length=140, default="Our Courses")
    subheading = models.CharField(max_length=220, blank=True)
    hero_image = models.ImageField(upload_to="courses_page/hero/", blank=True, null=True)
    cta_text = models.CharField(max_length=40, blank=True)
    cta_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Courses Page"
        verbose_name_plural = "Courses Page"
        constraints = [
            # Only one TRUE allowed; many FALSE allowed
            models.UniqueConstraint(
                fields=["is_active"],
                condition=Q(is_active=True),
                name="single_active_courses_page",
            )
        ]

    def __str__(self):
        return f"Courses Page – {self.headline}"

    def clean(self):
        if self.is_active and CoursesPage.objects.filter(is_active=True).exclude(pk=self.pk).exists():
            raise ValidationError("Only one Courses Page can be active at a time.")


class CoursePageItem(models.Model):
    """Courses shown on the /courses page ONLY."""
    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, help_text="Auto-filled from title if left blank")
    short_description = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="courses_page/items/", blank=True, null=True)

    duration = models.CharField(max_length=60, blank=True, help_text="e.g. 8 weeks / 24 sessions")
    level = models.CharField(max_length=20, choices=CourseLevel.choices, blank=True)
    price = models.DecimalField(max_digits=9, decimal_places=2, blank=True, null=True)
    apply_url = models.URLField(blank=True)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["is_featured"]),
            models.Index(fields=["order"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:150]
            candidate = base
            i = 1
            while CoursePageItem.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                suffix = f"-{i}"
                candidate = base[: (150 - len(suffix))] + suffix
                i += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        try:
            return reverse("main:courses")  # no detail page yet
        except Exception:
            return "#"

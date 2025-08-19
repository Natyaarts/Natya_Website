from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Course, Testimonial, AboutSection, AboutBullet,
    CallbackRequest, NewsletterSubscriber,
    AboutPage, AboutPageBullet, TeamMember, WhyPoint,
    GalleryImage,
    CoursesPage, CoursePageItem,
    Department, Job, CareerPerk, CareerFAQ,
    SiteConfig,
)

# ----- Home Courses -----
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "is_featured", "created_at")
    list_filter = ("is_featured", "created_at")
    search_fields = ("title", "description")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 50

# ----- Testimonials -----
@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("name", "quote")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 50

# ----- Home About -----
class AboutBulletInline(admin.TabularInline):
    model = AboutBullet
    extra = 2

@admin.register(AboutSection)
class AboutSectionAdmin(admin.ModelAdmin):
    list_display = ("headline_line1", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("headline_line1", "headline_line2", "subtext")
    inlines = [AboutBulletInline]
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 50

# ----- About Page -----
class AboutPageBulletInline(admin.TabularInline):
    model = AboutPageBullet
    extra = 2

@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    list_display = ("headline_line1", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("headline_line1", "headline_line2", "description")
    inlines = [AboutPageBulletInline]
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 50

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "role")
    ordering = ("order", "id")
    list_editable = ("order", "is_active")
    list_per_page = 50

@admin.register(WhyPoint)
class WhyPointAdmin(admin.ModelAdmin):
    list_display = ("title", "order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    ordering = ("order", "id")
    list_editable = ("order", "is_active")
    list_per_page = 50

# ----- Callback/Newsletter -----
@admin.register(CallbackRequest)
class CallbackRequestAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "preferred_time", "created_at")
    search_fields = ("name", "phone", "email", "interest")
    list_filter = ("preferred_time", "created_at")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 50

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "created_at")
    search_fields = ("email",)
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 50

# ----- Gallery -----
@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ("thumb", "title", "category", "is_featured", "order", "created_at")
    list_filter = ("category", "is_featured", "created_at")
    search_fields = ("title", "caption", "tags", "alt_text")
    ordering = ("order", "-created_at")
    list_editable = ("order", "is_featured")
    readonly_fields = ("preview", "created_at")
    save_on_top = True
    list_per_page = 50
    date_hierarchy = "created_at"

    fieldsets = (
        (None, {"fields": ("image", "preview", "title", "caption", "alt_text")}),
        ("Classification", {"fields": ("category", "tags", "event_date", "is_featured", "order")}),
        ("System", {"fields": ("created_at",)}),
    )

    @admin.display(description="Thumb")
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:48px;width:48px;object-fit:cover;border-radius:6px;" />', obj.image.url)
        return "—"

    @admin.display(description="Preview")
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height:200px;border-radius:8px;object-fit:cover;" />', obj.image.url)
        return "—"

# ----- /courses (SEPARATE) -----
@admin.register(CoursesPage)
class CoursesPageAdmin(admin.ModelAdmin):
    list_display = ("headline", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("headline", "subheading")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    fieldsets = (
        (None, {"fields": ("is_active", "title_prefix", "headline", "subheading", "hero_image")}),
        ("CTA", {"fields": ("cta_text", "cta_url")}),
    )

    # Make the saved object the only active one
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.is_active:
            CoursesPage.objects.exclude(pk=obj.pk).update(is_active=False)

@admin.register(CoursePageItem)
class CoursePageItemAdmin(admin.ModelAdmin):
    list_display = ("thumb", "title", "level", "order", "is_active", "created_at")
    list_filter = ("level", "is_active", "created_at")
    search_fields = ("title", "short_description", "description")
    ordering = ("order", "id")
    list_editable = ("order", "is_active")
    readonly_fields = ("slug", "preview", "created_at", "updated_at")
    date_hierarchy = "created_at"
    list_per_page = 50

    fieldsets = (
        ("Course", {"fields": ("title", "slug", "short_description", "description")}),
        ("Media", {"fields": ("image", "preview")}),
        ("Meta", {"fields": ("duration", "level", "price", "apply_url")}),
        ("Order/Visibility", {"fields": ("order", "is_active", "is_featured")}),
        ("System", {"fields": ("created_at", "updated_at")}),
    )

    @admin.display(description="Thumb")
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:44px;width:44px;object-fit:cover;border-radius:6px;" />', obj.image.url)
        return "—"

    @admin.display(description="Preview")
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height:220px;border-radius:8px;object-fit:cover;" />', obj.image.url)
        return "—"

# ----- Careers -----
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "order")
    list_editable = ("is_active", "order")
    search_fields = ("name", "slug")
    ordering = ("order", "name")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "department", "display_location_admin", "type", "is_active", "posted_at")
    list_filter = ("is_active", "department", "type", "posted_at")
    search_fields = ("title", "short_description", "description", "responsibilities", "requirements", "department__name")
    readonly_fields = ("slug",)
    ordering = ("-posted_at",)
    date_hierarchy = "posted_at"
    autocomplete_fields = ("department",)

    @admin.display(description="Location")
    def display_location_admin(self, obj):
        return obj.display_location

@admin.register(CareerPerk)
class CareerPerkAdmin(admin.ModelAdmin):
    list_display = ("title", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order", "id")

@admin.register(CareerFAQ)
class CareerFAQAdmin(admin.ModelAdmin):
    list_display = ("question", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order", "id")

# ----- Site-wide Settings (Singleton) -----
@admin.register(SiteConfig)
class SiteConfigAdmin(admin.ModelAdmin):
    list_display = ("site_name", "single_location_name", "careers_email")
    fieldsets = (
        (None, {"fields": ("site_name", "single_location_name", "careers_email")}),
        ("Optional", {"fields": ("address_text", "map_url")}),
    )

    def has_add_permission(self, request):
        from .models import SiteConfig as _SC
        if _SC.objects.exists():
            return False
        return super().has_add_permission(request)

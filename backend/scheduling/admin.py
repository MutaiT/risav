from django.contrib import admin

from .models import StaffMember, WorkingHours


class WorkingHoursInline(admin.TabularInline):
    model = WorkingHours
    extra = 0


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ['name', 'business', 'is_active']
    list_filter = ['business', 'is_active']
    filter_horizontal = ['services']
    inlines = [WorkingHoursInline]

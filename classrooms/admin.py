from django.contrib import admin

from .models import Classroom, Membership

admin.site.register((Classroom, Membership))

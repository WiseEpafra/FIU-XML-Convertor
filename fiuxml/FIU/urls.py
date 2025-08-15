from django.urls import path
from .views import csv_to_nested_xml_view

urlpatterns = [
    path('', csv_to_nested_xml_view, name='csv_to_xml'),
]

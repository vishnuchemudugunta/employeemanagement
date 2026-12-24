from django.urls import path 

from EmployeeApp import views

urlpatterns=[
    path('',views.get_employees_view,name='list'),
    path('employee_list/',views.get_employees_view,name='list'),
    path('employee_create/',views.create_employee_view,name='create'),
    path('employee_detail/<int:pk>',views.employee_detail_view,name='detail'),
    path('employee_update/<int:pk>',views.update_employee_view,name='update'),
    path('employee_delete/<int:pk>',views.delete_employee_view,name='delete'),
    path('employee_login/',views.login_view,name='login'),
    path('employee_logout/',views.logout_view,name='logout')
]
from django.shortcuts import render,redirect
from django.http import HttpResponse
import json
import requests
from EmployeeApp.forms import EmployeeForm,LoginForm
from django.contrib.auth import logout

base_url='http://127.0.0.1:5659/apiapp/list/'


def get_employees_view(request):

    search = request.GET.get('search')

    try:
        token = request.session.get('user_token')

        if not token:
            return redirect('login')

        header = {
            'Authorization': f'Bearer {token}'
        }

        response = requests.get(
            base_url,
            params={'search': search} if search else {},
            headers=header,
            timeout=30
        )

        if response.status_code == 200:
            try:
                employee_list = response.json()
            except ValueError:
                context = {
                    'message': 'Invalid JSON data'
                }
            else:
                context = {
                    'employee_list': employee_list
                }

        elif response.status_code == 401:
            request.session.flush()
            return redirect('login')

        elif response.status_code == 403:
            context = {
                'message': 'You do not have permission'
            }

        elif response.status_code == 404:
            context = {
                'message': 'No employee endpoint found'
            }

        else:
            context = {
                'message': response.text
            }

    except requests.exceptions.ConnectionError:
        context = {
            'message': 'Server stopped'
        }

    except requests.exceptions.Timeout:
        context = {
            'message': 'Request timed out'
        }

    except Exception as e:
        context = {
            'message': str(e)
        }

    return render(request, 'list.html', context)


def create_employee_view(request):
    if request.method=='POST':
        form=EmployeeForm(request.POST)
        if form.is_valid():
            employee={
                'name':form.cleaned_data['name'],
                'city':form.cleaned_data['city'],
                'salary':form.cleaned_data['salary'],
            }
            try:
                response=requests.post(base_url,json=employee)
            except requests.exceptions.ConnectionError:
                context={
                    'form':form,
                    'message':'server stop'
                }
            except Exception as e:
                context={
                    'form':form,
                    'message':str(e)
                }
            else:
                if response.status_code == 201:
                    return redirect('list')
                elif response.status_code == 400:
                    context={
                        'form':form,
                        'message':'bad request'
                    }
                elif response.status_code == 401:
                    pass
                else:
                    context={
                        'form':form,
                        'message':'something went wrong'
                    }
        else:
            context={
                'form':form,
                'message':'plz send valid data'
            }
        return render(request,template_name='create.html',context=context)
        
    else:
        form=EmployeeForm()
        context={
            'form':form
        }
        return render(request,template_name='create.html',context=context)


def employee_detail_view(request,pk):
    try:
        response=requests.get(base_url+str(pk)+'/')
    except requests.exceptions.ConnectionError:
        context={
            'message':'server stoped'
        }
    except Exception as e:
        context={
            'message': str(e)
        }
    else:
        if response.status_code == 200:
            try:
                employee=response.json()
            except requests.exceptions.JSONDecodeError:
                context={
                    'message':'inavalid json type data'
                }
            except Exception as e:
                context={
                    'message': str(e)
                }
            else:
                context={
                    'employee':employee
                }
        elif response.status_code == 404:
            context={
                'message':'empolyee not found'
            }
        elif response.status_code == 401 :
            pass
        else:
            context={
                'message':response.text
            } 
        return render(request,template_name='detail.html',context=context)   

def update_employee_view(request,pk):
    if request.method == 'POST':
        form=EmployeeForm(request.POST)
        if form.is_valid():
            employee={
                'name':form.cleaned_data['name'],
                'city':form.cleaned_data['city'],
                'salary':form.cleaned_data['salary']
            }
            try:
                response=requests.put(base_url+str(pk)+'/',json=employee)
            except requests.exceptions.ConnectionError:
                context={
                    'form':form,
                    'message':'server stop'
                }
            except Exception as e:
                context={
                    'form':form,
                    'message':str(e)
                }
            else:
                if response.status_code == 200:
                    return redirect('list')
                elif response.status_code == 400:
                    context={
                        'form':form,
                        'message':'bad request'
                    }
                elif response.status_code == 401:
                    pass
                else:
                    context={
                        'form':form,
                        'message':'something went wrong'
                    }  
        else:
            context={
                'message':'plz send valid data'
            } 
        return render(request,template_name='update.html',context=context)
    else:
        try:
            response=requests.get(base_url+str(pk)+'/')
            
        except requests.exceptions.ConnectionError:
            context={
                'message':'server stoped'
            }
        except Exception as e:
            context={
                'message':str(e)
            } 
        else:
            if response.status_code == 200:
                try:
                    data=response.json()
                except requests.JSONDecodeError:
                    context={
                        'message':'invalid json type'
                    }
                else:
                    form=EmployeeForm(initial=data)
                    context={
                         'form':form
                    }
                return render(request,template_name='update.html',context=context)
            elif response.status_code == 404:
                context={
                    'message':'request employee not found'
                }
            elif response.status_code == 401:
                pass
            elif response.status_code == 400:
                context={
                    'message':'bad request'
                }
            else:
                context={
                    'message':'something went wrong'
               }
        return render(request,template_name='update.html',context=context)


def delete_employee_view(request, pk):
    if request.method == 'POST':
        try:
            response = requests.delete(base_url + str(pk) + '/')

        except requests.exceptions.ConnectionError:
            context = {'message': 'stop server'}

        except Exception as e:
            context = {'message': str(e)}

        else:
            if response.status_code == 204:
                return redirect('list')

            elif response.status_code == 404:
                context = {'message': 'employee not found'}

            elif response.status_code == 401:
                context = {'message': 'unauthorized'}

            else:
                context = {'message': 'something went wrong'}

    else:
        try:
            response = requests.get(base_url + str(pk) + '/')

        except requests.exceptions.ConnectionError:
            context = {'message': 'stop server'}

        except Exception as e:
            context = {'message': str(e)}

        else:
            if response.status_code == 200:
                try:
                    employee = response.json()

                except requests.exceptions.JSONDecodeError:
                    context = {'message': 'invalid json data'}

                except Exception as e:
                    context = {'message': str(e)}

                else:
                    context = {'employee': employee}

            elif response.status_code == 404:
                context = {'message': 'employee not found'}

            elif response.status_code == 401:
                context = {'message': 'unauthorized'}

            else:
                context = {'message': 'something went wrong'}

    return render(request, template_name='delete.html', context=context)


'''
def login_view(request):

    if request.method == 'POST':

        if request.session.get('user_token'):
            context = {
                'message': 'Already token created'
            }
            return render(request, 'login.html', context)

        username = request.POST.get('username')
        password = request.POST.get('password')

        data = {
            'username': username,
            'password': password
        }

        response = requests.post(
            'http://127.0.0.1:5659/apiapp/access_token/',
            data=data
        )

        if response.status_code != 200:
            context = {
                'message': response.text
            }
            return render(request, 'login.html', context)

        token = response.json()['token']

        request.session['user_token'] = token

        context = {
            'message': 'Token is created'
        }

        return redirect('list')

    else:
        form = LoginForm()

        context = {
            'form': form
        }

        return render(request, 'login.html', context)'''


def login_view(request):
    if request.method == 'POST':

        if request.session.get('user_token'):
            context = {
                'message': 'Already logged in'
            }
            return render(request, 'login.html', context)

        username = request.POST.get('username')
        password = request.POST.get('password')

        response = requests.post(
            'http://127.0.0.1:5659/apiapp/token/',
            data={
                'username': username,
                'password': password
            }
        )

        if response.status_code != 200:
            context = {
                'message': response.text
            }
            return render(request, 'login.html', context)

        tokens = response.json()

        request.session['user_token'] = tokens['access']
        request.session['refresh_token'] = tokens['refresh']

        context = {
            'message': 'JWT tokens created successfully'
        }

        return render(request, 'login.html', context)

    else:
        form = LoginForm()
        context = {
            'form': form
        }
        return render(request, 'login.html', context)


def logout_view(request):
    logout(request)
    return redirect('login')

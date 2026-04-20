from django.shortcuts import render,redirect
from django.contrib.auth.models import User
# from django.http import HttpResponse
from .forms import CreateUserForm, LoginForm, UpdateUserForm

from payment.forms import ShippingForm
from payment.models import ShippingAddress

from payment.models import Order, OrderItem

from django.contrib.sites.shortcuts import get_current_site

from . token import user_tokenizer_generate

from django.template.loader import render_to_string
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from django.core.mail import EmailMessage
from django.contrib import messages

from django.contrib.auth.models import auth
from django.contrib.auth import authenticate, login, logout

from django.contrib.auth.decorators import login_required
from django.contrib import messages


def register(request):
    form = CreateUserForm()
    
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            user.is_active = False
            user.save()
            
            #email varification setup(templete)
            
            current_site = get_current_site(request)
            subject = 'Account varification e-mail'
            
            message = render_to_string('account/registration/email-varification.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': user_tokenizer_generate.make_token(user),
                
            })
            
            # user.email_user(subject=subject, massage=massage)
            # user.email_user(subject=subject, message=message)
            email = EmailMessage(subject,message,None,[user.email])
            email.content_subtype = "html"  # THIS makes it HTML
            email.send()
            
            
            return redirect('email-varification-sent')
        
    context = {'form': form}
    
    
    return render(request, 'account/registration/register.html', context=context)


def email_varification(request, uidb64, token):
    #unique id
    unique_id = force_str(urlsafe_base64_decode(uidb64))
    user = User.objects.get(pk=unique_id)
    
    #success
    
    if user and user_tokenizer_generate.check_token(user, token):
        user.is_active = True
        user.save()
        
        return redirect('email-varification-success')
    
    #failed
    
    else:
        return redirect('email-varification-failed')
    

def email_varification_sent(request):
    return render(request, 'account/registration/email-varification-sent.html')

def email_varification_success(request):
    return render(request, 'account/registration/email-varification-success.html')


def email_varification_failed(request):
    return render(request, 'account/registration/email-varification-failed.html')





def my_login(request):
    form = LoginForm()
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        
        if form.is_valid():
            username = request.POST.get('username')
            password = request.POST.get('password')
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                auth.login(request, user)
                
                return redirect("dashboard")
        else:
            messages.error(request, "Invalid username or password!")
            
    context  = {'form': form}
    
    return render(request, 'account/my-login.html', context=context)



#logout

def user_logout(request):
    # auth.logout(request)
    cart = request.session.get('cart', None)
    
    logout(request)
    
    messages.success(request, "Logout success")
    
    if cart is not None:
        request.session['cart'] = cart
    # try:
    #     for key in list(request.session.keys()):
    #         if key == 'session_key':
    #             continue
    #         else:
    #             request.session[key]
    
        
    # except KeyError:
    #     pass
    
    return redirect('store')



@login_required(login_url='my-login')
def dashoboard(request):
    return render(request, 'account/dashboard.html')


@login_required(login_url='my-login')
def profile_management(request):
    
    user_form = UpdateUserForm(instance=request.user)
    
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        
        if user_form.is_valid():
            user_form.save()
            
            messages.warning(request, "Account updated!")
            
            return redirect('dashboard')
    
    context = {'user_form': user_form}
    
    return render(request, 'account/profile-management.html', context=context)


@login_required(login_url='my-login')
def delete_account(request):
    user = User.objects.get(id=request.user.id)
    
    if request.method == 'POST':
        user.delete()
        messages.error(request, "Account deleted!")
        
        return redirect('store')
    
    
    return render(request, 'account/delete-account.html')




#shipping view

@login_required(login_url='my-login')
def manage_shipping(request):
    try:
        #account user with shipment information
        
        shipping = ShippingAddress.objects.get(user=request.user.id)
    
    except ShippingAddress.DoesNotExist:
        #account user with no shipment information
        
        shipping = None
        
    form = ShippingForm(instance=shipping)
    
    if request.method == 'POST':
        form = ShippingForm(request.POST, instance=shipping)
        
        if form.is_valid():
            #assign user foreign key in that object
            
            shipping_user = form.save(commit=False)
            
            #adding the foreign key itself
            
            shipping_user.user = request.user
            
            shipping_user.save()
            
            return redirect('dashboard')
        
    context = {'form': form}
    return render(request, 'account/manage-shipping.html', context=context)


@login_required(login_url='my-login')
def track_orders(request):
    try:
        orders =OrderItem.objects.filter(user=request.user)
        context = {'orders': orders}
        
        return render(request, 'account/track-orders.html', context=context)
    
    except:
        return render(request, 'account/track-orders.html', context=context)
        
    return render(request, 'account/track-orders.html')
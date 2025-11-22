from django.shortcuts import redirect


def login_required(view_function):
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')  
        return view_function(request, *args, **kwargs)  
    return wrapped_view




def guest_required(view_function):
    def wrapped_view(request, *args, **kwargs):
        # Agar user authenticated hai toh 'home' par redirect karein
        if request.user.is_authenticated:
            return redirect('home')  # Replace 'home' with correct URL name
        return view_function(request, *args, **kwargs)  # Agar unauthenticated hai toh original view render karein
    return wrapped_view



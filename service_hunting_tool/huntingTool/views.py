from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate, login, logout
from .forms import userRegistrationForm, searchParametersForm
from .decorator import login_required, guest_required
from .scraper import data_scrap
from django.http import JsonResponse
from scrapy.utils.project import get_project_settings
from .models import ScrapData
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
import matplotlib.pyplot as plt
plt.switch_backend('Agg')
import seaborn as sns
import io
from django.http import HttpResponse




# Create your views here.
@login_required
def home(request):
    return render(request, 'index.html')

@guest_required
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)  
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


def register(request):
    if request.method == 'POST':
        form = userRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit = False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return redirect ('login')
    else:
            initial_data = {'username':'', 'email':'', 'password':'', 'passwordConfirmation':''}
            form = userRegistrationForm(initial=initial_data)
    return render(request, 'register.html', {'form':form})



def logout_view(request):
     logout(request)  
     return redirect('login')



@login_required
def search_services(request):
    if request.method == "POST":
        # Get user input from the form
        keywords = request.POST.get("keywords")
        seller_type = request.POST.get("seller_type")
        seller_country = request.POST.get("seller_country")

        # Call the scraper function with form inputs
        services = data_scrap(keywords, seller_type, seller_country)

        for gig in services:
                ScrapData.objects.create(
                    title=gig['title'],
                    description=gig['description'],
                    price=gig['price'],
                    sales=gig['sales'],
                    rating=gig['rating'],
                    seller=gig['seller'],
                    seller_rank=gig['seller_rank']
                )

        # Render the results page with the scraped data
        return render(request, "search_results.html", {"services": services, "keywords": keywords})

    # Render the search form for GET requests
    return render(request, "search_services.html")

@login_required
def insights_view(request):
    # Load data from the database
    gigs = ScrapData.objects.all().values()
    df = pd.DataFrame(gigs)

    if df.empty:
        # Handle the case where the DataFrame is empty
        context = {
            'avg_rating': 0,
            'total_sales': 0,
            'top_keywords': [],
            'country_sales': {},
            'rank_ratings': {},
        }
        return render(request, 'insights_view.html', context)

    # Data Cleaning
    # Handle missing columns gracefully
    df['rating'] = pd.to_numeric(df.get('rating', pd.Series()), errors='coerce')
    df['sales'] = pd.to_numeric(df.get('sales', pd.Series()).fillna('').str.replace(',', ''), errors='coerce')
    df['price'] = pd.to_numeric(df.get('price', pd.Series()).fillna('').str.replace('$', ''), errors='coerce')

    # Aggregate Statistics
    avg_rating = df['rating'].mean()
    total_sales = df['sales'].sum()

    # Keyword Analysis
    vectorizer = CountVectorizer(stop_words='english')
    df['description'] = df.get('description', pd.Series()).fillna('')
    if not df['description'].isnull().all():
        X = vectorizer.fit_transform(df['description'])
        keywords = vectorizer.get_feature_names_out()
        counts = X.sum(axis=0)
        keyword_freq = dict(zip(keywords, counts))
        top_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)[:10]
    else:
        top_keywords = []

    # Grouping by Seller Country
    if 'seller_country' in df.columns:
        country_sales = df.groupby('seller_country')['sales'].sum().sort_values(ascending=False)
    else:
        country_sales = pd.Series(dtype=float)

    # Grouping by Seller Rank
    if 'seller_rank' in df.columns:
        rank_ratings = df.groupby('seller_rank')['rating'].mean()
    else:
        rank_ratings = pd.Series(dtype=float)

    # Pass insights to the template
    context = {
        'avg_rating': avg_rating,
        'total_sales': total_sales,
        'top_keywords': top_keywords,
        'country_sales': country_sales.to_dict(),
        'rank_ratings': rank_ratings.to_dict(),
    }
    return render(request, 'insights_view.html', context)


@login_required
def visualize_data(request):
    gigs = ScrapData.objects.all().values()
    df = pd.DataFrame(gigs)

    # Clean and prepare data
    df['sales'] = pd.to_numeric(df['sales'], errors='coerce')
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')

    

    # Example: Top Seller Countries by Sales
    country_sales = df.groupby('seller')['sales'].sum().sort_values(ascending=False).head(5)

    # Create Bar Chart
    plt.figure(figsize=(8, 6))
    country_sales.plot(kind='bar', color='skyblue')
    plt.title('Top Seller by Sales')
    plt.ylabel('Total Sales')
    plt.xlabel('Country')

    # Save chart to an HTTP response
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    return HttpResponse(buf, content_type='image/png')



def sales_pie_chart(request):
    gigs = ScrapData.objects.all().values()
    df = pd.DataFrame(gigs)

    # Sales by Country
    df['sales'] = pd.to_numeric(df['sales'], errors='coerce')
    df['sales'] = df['sales'].fillna(0)
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    plt.tight_layout()  # Adjust layout to make it more readable
    country_sales = df.groupby('seller')['sales'].sum()

    # Pie Chart
    plt.figure(figsize=(15, 8))
    country_sales.plot(kind='pie', autopct='%1.1f%%')
    plt.title('Sales Distribution by Country')

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    return HttpResponse(buf, content_type='image/png')






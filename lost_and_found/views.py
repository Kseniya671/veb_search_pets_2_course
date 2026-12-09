from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q, Avg
from django.contrib.auth.decorators import login_required
from .models import Listing, Location, AnimalSpecies, Animal

# 1. Лента объявлений (её не хватало)
def listing_list(request):
    listings = Listing.published.all()
    return render(
        request, 
        'lost_and_found/listing/list.html', 
        {'listings': listings}
    )

# 2. Детальная страница объявления
def listing_detail(request, id):
    listing = get_object_or_404(
        Listing.published, 
        id=id
    )
    return render(
        request, 
        'lost_and_found/listing/detail.html', 
        {'listing': listing}
    )

# 3. Статистика (Дашборд)
def statistics(request):
    by_species = (
        AnimalSpecies.objects
        .annotate(total=Count('animalbreed__animal__listings'))
        .filter(total__gt=0)
        .order_by('-total')
    )
    context = {
        'labels': [s.species_name for s in by_species],
        'data': [s.total for s in by_species],
    }
    return render(request, 'lost_and_found/statistics.html', context)

# 4. Главная страница
def home(request):
    # Виджет: Счётчики (aggregate)
    counters = Listing.objects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(status='AC')),
        lost=Count('id', filter=Q(listing_type='LOST'))
    )

    # Виджет: Последние объявления (filter + exclude + select_related)
    latest_listings = (
        Listing.objects
        .filter(status='AC')
        .exclude(animal__species__species_name='')
        .select_related('animal', 'animal__species', 'location', 'user')
        .order_by('-created_at')[:6]
    )

    # Виджет: Топ городов (annotate)
    top_cities = (
        Location.objects
        .annotate(total=Count('listing'))
        .filter(total__gt=0)
        .order_by('-total')[:5]
    )

    avg_images = Listing.objects.annotate(img_count=Count('images')).aggregate(avg=Avg('img_count'))

    context = {
        'counters': counters,
        'latest_listings': latest_listings,
        'top_cities': top_cities,
        'avg_images': avg_images,
        'is_superuser': request.user.is_authenticated and request.user.is_superuser,
    }
    return render(request, 'lost_and_found/home.html', context)
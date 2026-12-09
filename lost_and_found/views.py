from django.db.models import Count, Q, Avg
from django.contrib.auth.decorators import login_required
from .models import Listing, Location, AnimalSpecies, Animal

def home(request):
    # 1. Виджет: Счётчики (aggregate)
    counters = Listing.objects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(status='AC')),
        lost=Count('id', filter=Q(listing_type='LOST'))
    )

    # 2. Виджет: Последние объявления (filter + exclude + select_related)
    latest_listings = (
        Listing.objects
        .filter(status='AC') # только активные
        .exclude(animal__species__species_name='') # исключаем пустые виды
        .select_related('animal', 'animal__species', 'location', 'user')
        .order_by('-created_at')[:6]
    )

    # 3. Виджет: Топ городов (annotate)
    top_cities = (
        Location.objects
        .annotate(total=Count('listing'))
        .filter(total__gt=0)
        .order_by('-total')[:5]
    )

    # Дополнительно: среднее число фото на объявление (демонстрация Avg)
    avg_images = Listing.objects.annotate(img_count=Count('images')).aggregate(avg=Avg('img_count'))

    context = {
        'counters': counters,
        'latest_listings': latest_listings,
        'top_cities': top_cities,
        'avg_images': avg_images,
        'is_superuser': request.user.is_authenticated and request.user.is_superuser,
    }
    return render(request, 'lost_and_found/home.html', context)
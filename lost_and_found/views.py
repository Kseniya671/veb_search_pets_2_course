from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta

from .models import Listing, Animal, AnimalSpecies, Location, Favorite


def listing_list(request):
    listings = Listing.published.all()
    return render(
        request,
        'lost_and_found/listing/list.html',
        {'listings': listings}
    )


def listing_detail(request, id):
    listing = get_object_or_404(Listing.published, id=id)
    return render(
        request,
        'lost_and_found/listing/detail.html',
        {'listing': listing}
    )


def statistics(request):
    """Страница со статистикой и графиками (Chart.js)."""
    # 1. Объявления по видам животных
    by_species = (
        AnimalSpecies.objects
        .annotate(total=Count('animalbreed__animal__listings'))
        .filter(total__gt=0)
        .order_by('-total')
    )

    # 2. Объявления по типу (потеряно/найдено)
    by_type = (
        Listing.objects
        .values('listing_type')
        .annotate(total=Count('id'))
        .order_by('listing_type')
    )

    # 3. Объявления по статусам
    by_status = (
        Listing.objects
        .values('status')
        .annotate(total=Count('id'))
    )

    # 4. Топ-5 городов по количеству объявлений
    top_cities = (
        Location.objects
        .annotate(total=Count('listing'))
        .filter(total__gt=0)
        .order_by('-total')[:5]
    )

    # 5. Динамика за последние 30 дней (по дням)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    daily = (
        Listing.objects
        .filter(created_at__gte=thirty_days_ago)
        .extra(select={'day': 'date(created_at)'})
        .values('day')
        .annotate(total=Count('id'))
        .order_by('day')
    )

    context = {
        'by_species': by_species,
        'by_type': by_type,
        'by_status': by_status,
        'top_cities': top_cities,
        'daily': daily,
        # данные для Chart.js. сразу в JSON виде
        'species_labels': [s.species_name for s in by_species],
        'species_data': [s.total for s in by_species],
        'type_labels': [t['listing_type'] for t in by_type],
        'type_data': [t['total'] for t in by_type],
        'status_labels': [s['status'] for s in by_status],
        'status_data': [s['total'] for s in by_status],
        'cities_labels': [c.city for c in top_cities],
        'cities_data': [c.total for c in top_cities],
        'daily_labels': [str(d['day']) for d in daily],
        'daily_data': [d['total'] for d in daily],
    }
    return render(request, 'lost_and_found/statistics.html', context)
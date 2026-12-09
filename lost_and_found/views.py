from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q
from .models import Listing, AnimalSpecies

def listing_list(request):
    listings = Listing.published.all()
    return render(request, 'lost_and_found/listing/list.html', {'listings': listings})

def listing_detail(request, id):
    listing = get_object_or_404(Listing.published, id=id)
    return render(request, 'lost_and_found/listing/detail.html', {'listing': listing})

def statistics(request):
    # Данные для карточек (общее количество)
    total_listings = Listing.objects.count()
    active_listings = Listing.objects.filter(status='AC').count()
    lost_listings = Listing.objects.filter(listing_type='LOST').count()
    
    # Данные для графика (по видам животных)
    by_species = (
        AnimalSpecies.objects
        .annotate(total=Count('animalbreed__animal__listings'))
        .filter(total__gt=0)
        .order_by('-total')
    )
    
    context = {
        'total_listings': total_listings,
        'active_listings': active_listings,
        'lost_listings': lost_listings,
        'labels': [s.species_name for s in by_species],
        'data': [s.total for s in by_species],
    }
    return render(request, 'lost_and_found/statistics.html', context)
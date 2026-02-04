/* assets/js/details-pro.js */

document.addEventListener('DOMContentLoaded', async () => {
    
    // 1. GET ID
    const urlParams = new URLSearchParams(window.location.search);
    let propertyId = urlParams.get('id');

    // Fallback for clean URL (/property-details/MH001)
    if (!propertyId) {
        const path = window.location.pathname.split('/');
        propertyId = path.pop() || path.pop(); 
    }

    if (!propertyId || propertyId.includes('html')) {
        // If still no ID (local testing), handle gracefully
        console.warn("No ID found in URL");
    }

    // 2. DATA SOURCES
    const dataSources = [
        '/data/apartments.json', '/data/offices.json', 
        '/data/pgdata.json', '/data/plots.json', '/data/villas.json'
    ];

    try {
        // Fetch all files
        const promises = dataSources.map(url => fetch(url).then(r => r.ok ? r.json() : null));
        const results = await Promise.all(promises);

        // Find Property
        let foundProperty = null;
        for (const fileData of results) {
            if (!fileData) continue;
            // Handle both Array [...] and Object {"ID":{...}} formats
            const list = Array.isArray(fileData) ? fileData : Object.values(fileData);
            foundProperty = list.find(p => String(p.id) === String(propertyId));
            if (foundProperty) break;
        }

        if (foundProperty) {
            renderPage(foundProperty);
        } else {
            document.getElementById('loading-spinner').innerHTML = '<h3 class="text-danger">Property Not Found</h3>';
        }

    } catch (e) {
        console.error(e);
    }
});

function renderPage(prop) {
    // A. HELPERS
    const city = prop.location?.city || prop.city || "Tricity";
    const sector = prop.location?.sector || "";
    const address = `${sector}, ${city}`;
    const price = formatPrice(prop.price);
    
    // B. TEXT CONTENT
    document.getElementById('detail-title').textContent = prop.title;
    document.getElementById('detail-address').textContent = address;
    document.getElementById('detail-price').innerHTML = price;
    document.getElementById('detail-desc').textContent = prop.description || "No description provided.";
    document.getElementById('detail-type').textContent = prop.type || "Property";
    document.getElementById('detail-area').textContent = prop.area || prop.plot_area || "N/A";
    
    // Badge Color
    const badge = document.getElementById('detail-badge');
    badge.textContent = prop.status || 'Available';
    if(prop.status?.includes('Sale')) badge.classList.add('bg-success');
    else if(prop.status?.includes('Rent')) badge.classList.add('bg-primary');
    else badge.classList.add('bg-dark');

    // Beds Logic (Hide if Plot/Commercial)
    if(prop.beds) {
        document.getElementById('detail-beds').textContent = prop.beds;
    } else {
        document.getElementById('bed-stat').style.display = 'none';
    }

    // C. IMAGES (PRO GALLERY)
    const gallery = document.getElementById('gallery-container');
    const mobileCarousel = document.getElementById('mobile-carousel-inner');

    
    // Normalize images (handle array or single string)
    let images = [];
    if(prop.images && prop.images.length > 0) images = prop.images;
    else if(prop.image) images = [prop.image];
    else images = ['https://via.placeholder.com/800x500?text=No+Image'];

    // 1. Build Desktop Grid (Max 3 images shown for layout)
  // 1. CLEAR & RESET CSS
    gallery.innerHTML = '';
    gallery.className = 'gallery-grid'; // Reset class
    if (images.length === 1) {
        // --- FIX: Add specific class for single image ---
        gallery.classList.add('single-image');
        
        const img = document.createElement('img');
        img.src = images[0];
        img.alt = prop.title;
        img.onclick = () => window.open(images[0], '_blank'); // Click to zoom
        gallery.appendChild(img);

    } else {
        // --- Standard Airbnb 3-Grid Layout ---
        images.slice(0, 3).forEach((imgSrc) => {
            const img = document.createElement('img');
            img.src = imgSrc;
            img.alt = prop.title;
            gallery.appendChild(img);
        });
    }

    // 2. Build Mobile Carousel
    mobileCarousel.innerHTML = '';
    images.forEach((imgSrc, index) => {
        const div = document.createElement('div');
        div.className = `carousel-item ${index === 0 ? 'active' : ''}`;
        div.innerHTML = `<img src="${imgSrc}" class="d-block w-100" style="height: 300px; object-fit: cover;">`;
        mobileCarousel.appendChild(div);
    });
    const bedStat = document.getElementById('bed-stat');
    if (prop.beds && prop.beds !== '0' && prop.beds !== 0) {
        document.getElementById('detail-beds').textContent = prop.beds;
        bedStat.style.display = 'flex';
    } else {
        bedStat.style.display = 'none'; // Completely hide the Beds circle
    }
    // D. AMENITIES / FEATURES
    const amenContainer = document.getElementById('amenities-container');
    const features = prop.features || prop.amenities || [];
    
    if(features.length > 0) {
        amenContainer.innerHTML = features.map(f => `
            <div class="col-6 col-md-4">
                <div class="amenity-pill">
                    <i class="bi bi-check-circle-fill text-success"></i> ${f}
                </div>
            </div>
        `).join('');
    } else {
        amenContainer.innerHTML = '<p class="text-muted">Contact for details.</p>';
    }

    // Reveal
    document.getElementById('loading-spinner').classList.add('d-none');
    document.getElementById('property-content').classList.remove('d-none');
}

function formatPrice(p) {
    if (!p) return '<small>Price on Request</small>';
    if (typeof p === 'number') return "₹" + p.toLocaleString('en-IN');
    if (String(p).match(/\d/)) return p; // Return as is if string contains numbers
    return `<small>${p}</small>`;
}
/* assets/js/details-pro.js */
let currentGalleryIndex = 0;
let currentGalleryMedia = [];
document.addEventListener('DOMContentLoaded', async () => {

    // 1. Get ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    let propertyId = urlParams.get('id');

    // Fallback for friendly URLs
    if (!propertyId) {
        const path = window.location.pathname.split('/');
        propertyId = path.pop() || path.pop();
    }

    // 2. Fetch Data
    const dataSources = [
        '/data/apartments.json', '/data/offices.json',
        '/data/pgdata.json', '/data/plots.json', '/data/villas.json'
    ];

    try {
        const promises = dataSources.map(url => fetch(url).then(r => r.ok ? r.json() : null));
        const results = await Promise.all(promises);

        let foundProperty = null;
        for (const fileData of results) {
            if (!fileData) continue;
            const list = Array.isArray(fileData) ? fileData : Object.values(fileData);
            foundProperty = list.find(p => String(p.id) === String(propertyId));
            if (foundProperty) break;
        }

        if (foundProperty) {
            renderPage(foundProperty);
        } else {
            document.getElementById('loading-spinner').innerHTML = '<div class="text-danger">Property Not Found</div>';
        }

    } catch (e) {
        console.error("Error loading data:", e);
    }
});

function renderPage(prop) {

    // A. Basic Info
    const city = prop.location?.city || prop.city || "";
    const sector = prop.location?.sector || "";
    document.getElementById('detail-title').textContent = prop.title;
    document.getElementById('detail-address').textContent = `${sector}, ${city}`;

    // B. Price Formatting
    const formattedPrice = formatPrice(prop.price);
    document.getElementById('sidebar-price').innerHTML = formattedPrice;

    // Populate fake "Room Cards" with price logic for visuals
    if (typeof prop.price === 'number') {
        document.getElementById('price-card-1').textContent = "₹" + (prop.price * 0.9).toLocaleString('en-IN'); // Slightly cheaper
        document.getElementById('price-card-2').textContent = "₹" + prop.price.toLocaleString('en-IN'); // Actual Price
    } else {
        document.getElementById('price-card-1').textContent = "On Request";
        document.getElementById('price-card-2').textContent = "On Request";
    }

    // C. Description
    document.getElementById('detail-desc').innerHTML = prop.description
        ? `<p>${prop.description}</p>`
        : "<p>Contact us for more details about this property.</p>";

    // D. Tag/Category
    const type = prop.type || "Property";
    const status = prop.status || "Available";
    document.getElementById('detail-category').textContent = `${status} - ${type}`;

    // E. Image Handling
    // E. Image / Video Handling
    const mediaContainer = document.getElementById('media-container');
    mediaContainer.innerHTML = "";

    let mediaSrc = null;

    if (prop.images && prop.images.length > 0) {
        mediaSrc = prop.images[0];
    } else if (prop.image) {
        mediaSrc = prop.image;
    }

    if (mediaSrc) {

        const extension = mediaSrc.split('.').pop().toLowerCase();

        // If video
        if (['mp4', 'webm', 'ogg'].includes(extension)) {
            mediaContainer.innerHTML = `
            <video 
                src="${mediaSrc}" 
                class="w-100 h-100 object-fit-cover"
                controls>
            </video>
        `;
        }
        // If image
        else {
            mediaContainer.innerHTML = `
            <img 
                src="${mediaSrc}" 
                class="w-100 h-100 object-fit-cover" 
                alt="Property Image">
        `;
        }

    } else {
        mediaContainer.innerHTML = `
        <img 
            src="https://via.placeholder.com/800x400?text=No+Media" 
            class="w-100 h-100 object-fit-cover">
    `;
    }
    // F. Amenities Grid Generator
    const amenGrid = document.getElementById('amenities-grid');
    const features = prop.features || prop.amenities || [];

    if (features.length > 0) {
        amenGrid.innerHTML = features.map(f => {
            // Simple logic to map text to icons (optional refinement)
            let icon = 'bi-check-circle';
            if (f.toLowerCase().includes('wifi')) icon = 'bi-wifi';
            if (f.toLowerCase().includes('ac') || f.toLowerCase().includes('condition')) icon = 'bi-snow';
            if (f.toLowerCase().includes('food')) icon = 'bi-egg-fried';
            if (f.toLowerCase().includes('clean')) icon = 'bi-stars';
            if (f.toLowerCase().includes('park')) icon = 'bi-car-front';

            return `
            <div class="col">
                <div class="amenity-item">
                    <div class="amenity-icon-box">
                        <i class="bi ${icon}"></i>
                    </div>
                    <span class="small fw-medium text-dark">${f}</span>
                </div>
            </div>`;
        }).join('');
    } else {
        amenGrid.innerHTML = '<p class="text-muted small">Amenities info available on request.</p>';
    }
    currentGalleryMedia = prop.images || [];
    // Hide Spinner, Show Content
    document.getElementById('loading-spinner').classList.add('d-none');
    document.getElementById('property-content').classList.remove('d-none');
    document.getElementById('loading-spinner').classList.add('d-none');
}

function formatPrice(p) {
    if (!p) return '<span class="fs-4">Ask for Price</span>';
    if (typeof p === 'number') return "₹" + p.toLocaleString('en-IN');
    return p;
}

function openGallery() {

    if (!currentGalleryMedia || currentGalleryMedia.length === 0) {
        alert("No media available");
        return;
    }

    currentGalleryIndex = 0;
    showGalleryMedia();

    const modal = new bootstrap.Modal(document.getElementById('galleryModal'));
    modal.show();
}

function showGalleryMedia() {

    const container = document.getElementById('gallery-media-container');
    container.innerHTML = "";

    const mediaSrc = currentGalleryMedia[currentGalleryIndex];
    const extension = mediaSrc.split('.').pop().toLowerCase();

    if (['mp4', 'webm', 'ogg'].includes(extension)) {
        container.innerHTML = `
            <video 
                src="${mediaSrc}" 
                class="w-100 rounded"
                controls
                autoplay>
            </video>
        `;
    } else {
        container.innerHTML = `
            <img 
                src="${mediaSrc}" 
                class="img-fluid rounded">
        `;
    }
}

// Next
document.addEventListener("click", function (e) {
    if (e.target && e.target.id === "nextMedia") {
        if (currentGalleryIndex < currentGalleryMedia.length - 1) {
            currentGalleryIndex++;
            showGalleryMedia();
        }
    }
});

// Previous
document.addEventListener("click", function (e) {
    if (e.target && e.target.id === "prevMedia") {
        if (currentGalleryIndex > 0) {
            currentGalleryIndex--;
            showGalleryMedia();
        }
    }
});
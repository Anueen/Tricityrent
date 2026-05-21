/* assets/js/details-pro.js */

// Global State
let currentProp = null;
let galleryImages = [];
let currentImgIdx = 0;

document.addEventListener('DOMContentLoaded', async () => {
    // 1. Get ID
    const urlParams = new URLSearchParams(window.location.search);
    let propId = urlParams.get('id');
    
    // Fallback for clean URLs
    if (!propId) {
        const path = window.location.pathname.split('/');
        propId = path.pop() || path.pop();
    }

    // 2. Load Data
    const dataSources = [
        '/data/apartments.json', 
        '/data/villas.json',
        '/data/plots.json', 
        '/data/offices.json',
        '/data/pgdata.json'
    ];

    try {
        const promises = dataSources.map(url => fetch(url).then(r => r.ok ? r.json() : null));
        const results = await Promise.all(promises);

        let found = null;
        for (const fileData of results) {
            if (!fileData) continue;
            // Handle both Array JSON and Object JSON (Key-Value)
            const list = Array.isArray(fileData) ? fileData : Object.values(fileData);
            found = list.find(p => String(p.id) === String(propId));
            if (found) break;
        }

        if (found) {
            // NORMALIZE DATA (Fix broken/missing fields)
            currentProp = normalizePropertyData(found);
            
            // RENDER PAGE
            renderPage(currentProp);
            
            // INJECT SCHEMA (For Google)
            injectSchema(currentProp);
        } else {
            document.body.innerHTML = `<div class="vh-100 d-flex justify-content-center align-items-center"><h3>Property Not Found</h3></div>`;
        }

    } catch (e) {
        console.error("Critical Error:", e);
    }
});

// ==========================================
// 1. DATA NORMALIZER (The Fixer)
// ==========================================
function normalizePropertyData(p) {
    // Fix Price: Convert "₹65,00,000" string to Number
    let rawPrice = p.price;
    let numPrice = 0;
    
    if (typeof rawPrice === 'string') {
        // Remove non-numeric characters except dots
        numPrice = Number(rawPrice.replace(/[^0-9.]/g, ''));
    } else {
        numPrice = rawPrice;
    }

    // Fix Images: Ensure it's always an array
    let imgs = [];
    if (p.images && p.images.length > 0) imgs = p.images;
    else if (p.image) imgs = [p.image];
    else imgs = ["https://via.placeholder.com/1200x800?text=No+Image"];

    // Clean Paths (Remove ../ if exists)
    imgs = imgs.map(src => src.replace('../', '/'));

    // Fix Amenities: Merge features & amenities
    let feats = [...(p.features || []), ...(p.amenities || [])];
    if (feats.length === 0) {
        // Auto-generate amenities based on type
        if(p.type.includes('Villa') || p.type.includes('House')) feats = ["Parking", "Water Supply", "Garden", "Security"];
        else if(p.type.includes('Office')) feats = ["Power Backup", "Fire Safety", "Parking", "Lift"];
        else feats = ["Prime Location", "Water Supply"];
    }

    // Fix Description: If missing, generate one
    let desc = p.description;
    if (!desc || desc.length < 10) {
        desc = generateAutoDescription(p, feats);
    }

    return {
        ...p,
        priceNumber: numPrice, // Clean number for logic
        displayImages: imgs,
        displayFeatures: feats,
        fullDescription: desc,
        locationStr: `${p.location?.sector || ""}, ${p.location?.city || p.city || "Mohali"}`
    };
}

// ==========================================
// 2. CONTENT GENERATORS (SEO Magic)
// ==========================================
function generateAutoDescription(p, feats) {
    const city = p.location?.city || "the Tricity area";
    const type = p.type || "property";
    
    return `
        Looking for a premium <strong>${type}</strong> in <strong>${city}</strong>? 
        Check out ${p.title}. This property is situated in a prime location offering excellent connectivity.
        <br><br>
        It comes equipped with top-tier amenities such as <strong>${feats.slice(0, 3).join(', ')}</strong>.
        Ideal for those looking for a ${p.status || 'move-in ready'} option. 
        Zero brokerage options available through TricityRent.
    `;
}

function renderPage(p) {
    // Title & Meta
    document.title = `${p.title} - ${p.locationStr} | TricityRent`;
    document.querySelector('meta[name="description"]').setAttribute("content", `Check out ${p.title} in ${p.locationStr}. Price: ${formatPrice(p)}. ${p.fullDescription.substring(0, 100)}...`);

    // Header
    document.getElementById('prop-title').textContent = p.title;
    document.getElementById('prop-location').innerHTML = `<i class="bi bi-geo-alt-fill text-warning"></i> ${p.locationStr}`;
    document.getElementById('prop-type').textContent = p.type;
    document.getElementById('prop-id').textContent = `ID: ${p.id}`;

    // Images
    galleryImages = p.displayImages;
    renderPhotoGrid(galleryImages);

    // Price
    const priceDisplay = formatPrice(p);
    document.getElementById('prop-price').innerHTML = priceDisplay;

    // Stats
    const statsDiv = document.getElementById('quick-stats');
    let statsHtml = '';
    if (p.beds) statsHtml += makeStat('bed', `${p.beds} BHK`);
    if (p.baths) statsHtml += makeStat('droplet', `${p.baths} Baths`);
    if (p.area || p.plot_area) statsHtml += makeStat('aspect-ratio', p.area || p.plot_area);
    statsHtml += makeStat('check-circle', p.status || 'Verified');
    statsDiv.innerHTML = statsHtml;

    // Description
    document.getElementById('prop-desc').innerHTML = p.fullDescription;

    // Amenities
    const amDiv = document.getElementById('amenities-list');
    amDiv.innerHTML = p.displayFeatures.map(f => `
        <div class="col"><div class="d-flex align-items-center gap-2">
            <i class="bi bi-patch-check-fill text-success"></i> ${f}
        </div></div>
    `).join('');

    // FAQ Generator
    const faqDiv = document.getElementById('seo-faq');
    faqDiv.innerHTML = `
        <div class="accordion-item">
            <h2 class="accordion-header"><button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#faq1">
                Is this property available for viewing?
            </button></h2>
            <div id="faq1" class="accordion-collapse collapse"><div class="accordion-body">
                Yes, ${p.title} is currently ${p.status || 'available'}. You can contact us to schedule a visit.
            </div></div>
        </div>
        <div class="accordion-item">
            <h2 class="accordion-header"><button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#faq2">
                Is there brokerage involved?
            </button></h2>
            <div id="faq2" class="accordion-collapse collapse"><div class="accordion-body">
                For most new projects and direct listings, we offer Zero Brokerage. Please confirm with our agent.
            </div></div>
        </div>
    `;

    // Reveal
    document.getElementById('loading-spinner').classList.add('d-none');
    document.getElementById('property-content').classList.remove('d-none');
}

// ==========================================
// 3. HELPERS
// ==========================================
function formatPrice(p) {
    // Logic: Hide price for Commercial/Rent/Villas
    const t = (p.type || "").toLowerCase();
    const s = (p.status || "").toLowerCase();
    const hide = ['office', 'commercial', 'rent', 'villa', 'kothi'].some(k => t.includes(k) || s.includes(k));

    if (hide || !p.priceNumber || p.priceNumber === 0) return `<span class="text-success fs-4">Price on Request</span>`;

    let val = p.priceNumber;
    if (val >= 10000000) return "₹ " + (val / 10000000).toFixed(2) + " Cr";
    else if (val >= 100000) return "₹ " + (val / 100000).toFixed(2) + " L";
    else return "₹ " + val.toLocaleString('en-IN');
}

function makeStat(icon, text) {
    return `<div class="d-flex align-items-center gap-2 bg-light px-3 py-2 rounded-pill border"><i class="bi bi-${icon}-fill text-success"></i> <span class="fw-bold text-dark small">${text}</span></div>`;
}

function renderPhotoGrid(imgs) {
    const container = document.getElementById('photo-grid');
    if (imgs.length === 0) return;

    // Main Image
    let html = `<div class="col-lg-6"><img src="${imgs[0]}" class="w-100 h-100 object-fit-cover rounded-start-4 cursor-pointer" onclick="openGallery(0)"></div>`;

    // Side Images
    if (imgs.length > 1) {
        html += `<div class="col-lg-6 d-none d-lg-block"><div class="row g-2 h-100">`;
        for (let i = 1; i < Math.min(imgs.length, 5); i++) {
            html += `<div class="col-6" style="height:50%"><img src="${imgs[i]}" class="w-100 h-100 object-fit-cover cursor-pointer hover-zoom" onclick="openGallery(${i})"></div>`;
        }
        html += `</div></div>`;
    }
    container.innerHTML = html;
}

// ==========================================
// 4. SCHEMA INJECTION (AEO Power)
// ==========================================
function injectSchema(p) {
    const schema = {
        "@context": "https://schema.org",
        "@type": "RealEstateListing",
        "name": p.title,
        "image": p.displayImages,
        "description": p.fullDescription,
        "url": window.location.href,
        "address": {
            "@type": "PostalAddress",
            "addressLocality": p.location?.city || "Mohali",
            "addressRegion": "Punjab",
            "addressCountry": "IN"
        },
        "price": p.priceNumber || "0",
        "priceCurrency": "INR"
    };

    const script = document.createElement('script');
    script.type = 'application/ld+json';
    script.text = JSON.stringify(schema);
    document.head.appendChild(script);
}

// ==========================================
// 5. INTERACTION
// ==========================================
window.openGallery = (idx) => {
    currentImgIdx = idx;
    document.getElementById('modalImage').src = galleryImages[idx];
    new bootstrap.Modal(document.getElementById('galleryModal')).show();
}

window.changeImage = (dir) => {
    currentImgIdx += dir;
    if (currentImgIdx < 0) currentImgIdx = galleryImages.length - 1;
    if (currentImgIdx >= galleryImages.length) currentImgIdx = 0;
    document.getElementById('modalImage').src = galleryImages[currentImgIdx];
}

window.contactAgent = (method) => {
    const msg = `Hi, I am interested in ${currentProp.title} (ID: ${currentProp.id}).`;
    if (method === 'whatsapp') window.open(`https://wa.me/919779317714?text=${encodeURIComponent(msg)}`);
    else window.open(`tel:+919779317714`);
}
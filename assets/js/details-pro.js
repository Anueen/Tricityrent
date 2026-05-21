/* ========================================================================
   TRICITY RENT PRO ENGINE (The Brain)
   - Fetches data from multiple JSONs
   - Normalizes bad data (fixes prices, missing images)
   - Auto-generates SEO descriptions & Schema
   - Handles Gallery & Contact Logic
   ======================================================================== */

// Global State
let currentProp = null;
let galleryImages = [];
let currentImgIdx = 0;

document.addEventListener('DOMContentLoaded', async () => {
    
    // 1. GET PROPERTY ID
    const urlParams = new URLSearchParams(window.location.search);
    let propId = urlParams.get('id');

    // Fallback: If URL is like /property/MOH001
    if (!propId) {
        const path = window.location.pathname.split('/');
        propId = path.pop() || path.pop(); 
    }

    // 2. DEFINE DATA SOURCES
    const dataSources = [
        '/data/apartments.json',
        '/data/villas.json',
        '/data/plots.json',
        '/data/offices.json',
        '/data/pgdata.json'
    ];

    try {
        // 3. FETCH ALL DATA IN PARALLEL
        const promises = dataSources.map(url => fetch(url).then(r => r.ok ? r.json() : null));
        const results = await Promise.all(promises);

        let found = null;

        // 4. FIND THE PROPERTY
        for (const fileData of results) {
            if (!fileData) continue;
            // Handle both Array [...] and Object { key: {...} } formats
            const list = Array.isArray(fileData) ? fileData : Object.values(fileData);
            
            // Loose comparison (==) allows string "1" to match number 1
            found = list.find(p => p.id == propId);
            if (found) break;
        }

        // 5. RENDER OR ERROR
        if (found) {
            // STEP A: Clean & Fix Data
            currentProp = normalizeData(found);
            
            // STEP B: Update UI
            renderPage(currentProp);
            
            // STEP C: Inject Google SEO Data
            injectSchema(currentProp);

            // Hide Loader
            document.getElementById('loading-spinner').classList.add('d-none');
            document.getElementById('property-content').classList.remove('d-none');
        } else {
            document.body.innerHTML = `
                <div class="vh-100 d-flex flex-column justify-content-center align-items-center bg-light">
                    <h1 class="display-1 fw-bold text-secondary">404</h1>
                    <p class="lead">Property Not Found</p>
                    <a href="/" class="btn btn-dark rounded-pill px-4">Go Home</a>
                </div>`;
        }

    } catch (e) {
        console.error("Engine Error:", e);
    }
});

/* ========================================================================
   1. DATA NORMALIZER (Fixes broken/missing data)
   ======================================================================== */
function normalizeData(p) {
    
    // Fix Price: Convert "₹65,00,000" string -> Number 6500000
    let rawPrice = p.price;
    let numPrice = 0;
    if (typeof rawPrice === 'string') {
        numPrice = Number(rawPrice.replace(/[^0-9.]/g, '')); // Strip symbols
    } else {
        numPrice = rawPrice;
    }

    // Fix Images: Ensure Array
    let imgs = [];
    if (p.images && p.images.length > 0) imgs = p.images;
    else if (p.image) imgs = [p.image];
    else imgs = ["https://via.placeholder.com/1200x800?text=No+Image+Available"]; // Fallback

    // Fix Amenities: Merge lists
    let feats = [...(p.features || []), ...(p.amenities || [])];
    
    // Auto-fill Amenities if missing (Based on Type)
    if (feats.length === 0) {
        const t = (p.type || "").toLowerCase();
        if(t.includes('villa') || t.includes('house')) feats = ["Parking", "Garden", "Water Supply", "Power Backup"];
        else if(t.includes('office')) feats = ["Fire Safety", "Lift", "Parking", "Security"];
        else feats = ["Prime Location", "Water Supply", "Connectivity"];
    }

    // Auto-generate Description if missing
    let desc = p.description;
    if (!desc || desc.length < 20) {
        desc = `Looking for a <strong>${p.type}</strong> in <strong>${p.location?.city || p.city}</strong>? 
        Check out ${p.title}. This property offers excellent value with amenities like ${feats.slice(0,3).join(', ')}. 
        Contact us today for a site visit.`;
    }

    return {
        ...p,
        priceNumber: numPrice,
        displayImages: imgs,
        displayFeatures: feats,
        fullDescription: desc,
        locationStr: `${p.location?.sector || ""}, ${p.location?.city || p.city || "Tricity"}`
    };
}

/* ========================================================================
   2. RENDER PAGE (Updates HTML)
   ======================================================================== */
function renderPage(p) {
    
    // --- Meta & Title ---
    document.title = `${p.title} | TricityRent`;
    const metaDesc = document.querySelector('meta[name="description"]');
    if(metaDesc) metaDesc.setAttribute("content", `Check out ${p.title} in ${p.locationStr}. ${p.fullDescription.substring(0, 100)}...`);

    // --- Header ---
    setText('prop-title', p.title);
    setHTML('prop-location', `<i class="bi bi-geo-alt-fill text-warning"></i> ${p.locationStr}`);
    setText('prop-type', p.type);
    setText('prop-id', `ID: ${p.id}`);

    // --- Photo Grid ---
    galleryImages = p.displayImages;
    renderPhotoGrid(galleryImages);

    // --- Price Logic (The "Price on Request" Rule) ---
    setHTML('prop-price', formatPrice(p));

    // --- Status Badge ---
    const statusEl = document.getElementById('prop-status');
    statusEl.innerText = p.status || "Available";
    if((p.status||"").toLowerCase().includes('sold')) {
        statusEl.className = "badge bg-secondary rounded-pill px-3 py-2";
    }

    // --- Stats Strip ---
    const statsDiv = document.getElementById('quick-stats');
    let statsHtml = '';
    if (p.beds) statsHtml += makeStat('bed', `${p.beds} Beds`);
    if (p.baths) statsHtml += makeStat('droplet', `${p.baths} Baths`);
    if (p.area || p.plot_area) statsHtml += makeStat('aspect-ratio', p.area || p.plot_area);
    if (p.type) statsHtml += makeStat('house', p.type);
    statsDiv.innerHTML = statsHtml;

    // --- Description ---
    setHTML('prop-desc', p.fullDescription);

    // --- Amenities ---
    const amDiv = document.getElementById('amenities-list');
    amDiv.innerHTML = p.displayFeatures.map(f => `
        <div class="col">
            <div class="d-flex align-items-center gap-2 p-2 border rounded bg-light">
                <i class="bi bi-check-circle-fill text-success"></i> 
                <span class="small fw-bold text-dark">${f}</span>
            </div>
        </div>
    `).join('');

    // --- Auto-Generate FAQ ---
    const faqDiv = document.getElementById('seo-faq');
    faqDiv.innerHTML = generateFAQ(p);
}

/* ========================================================================
   3. HELPER FUNCTIONS
   ======================================================================== */

// Safe Set Text
function setText(id, text) {
    const el = document.getElementById(id);
    if(el) el.textContent = text;
}
// Safe Set HTML
function setHTML(id, html) {
    const el = document.getElementById(id);
    if(el) el.innerHTML = html;
}

// Generate Stat Pill
function makeStat(icon, text) {
    return `<div class="d-flex align-items-center gap-2 bg-light px-3 py-2 rounded-pill border text-nowrap">
                <i class="bi bi-${icon}-fill text-success"></i> 
                <span class="fw-bold text-dark small">${text}</span>
            </div>`;
}

// Format Price Logic
function formatPrice(p) {
    const t = (p.type || "").toLowerCase();
    const s = (p.status || "").toLowerCase();
    
    // HIDE PRICE Keywords
    const hide = ['office', 'commercial', 'rent', 'villa', 'kothi', 'house', 'showroom'].some(k => t.includes(k) || s.includes(k));

    if (hide || !p.priceNumber || p.priceNumber === 0) {
        return `<span class="text-success fs-4">Price on Request</span>`;
    }

    let val = p.priceNumber;
    if (val >= 10000000) return "₹ " + (val / 10000000).toFixed(2) + " Cr";
    else if (val >= 100000) return "₹ " + (val / 100000).toFixed(2) + " L";
    else return "₹ " + val.toLocaleString('en-IN');
}

// Render Airbnb Grid
function renderPhotoGrid(imgs) {
    const container = document.getElementById('photo-grid');
    if (!container || imgs.length === 0) return;

    // 1. Main Image (Always exists)
    let html = `
    <div class="col-lg-6 h-100">
        <img src="${imgs[0]}" class="w-100 h-100 object-fit-cover rounded-start-4 cursor-pointer hover-zoom" onclick="openGallery(0)" style="min-height: 300px;">
    </div>`;

    // 2. Side Images (Desktop only)
    if (imgs.length > 1) {
        html += `<div class="col-lg-6 d-none d-lg-block h-100"><div class="row g-1 h-100">`;
        
        // Loop up to 4 extra images
        const limit = Math.min(imgs.length, 5);
        for (let i = 1; i < limit; i++) {
            html += `
            <div class="col-6" style="height: 50%;">
                <img src="${imgs[i]}" class="w-100 h-100 object-fit-cover cursor-pointer hover-zoom" onclick="openGallery(${i})">
            </div>`;
        }
        html += `</div></div>`;
    }
    container.innerHTML = html;
}

// Generate FAQ HTML
function generateFAQ(p) {
    return `
    <div class="accordion-item border-0 border-bottom">
        <h2 class="accordion-header"><button class="accordion-button collapsed fw-bold shadow-none bg-white" type="button" data-bs-toggle="collapse" data-bs-target="#faq1">
            Is ${p.title} available for visit?
        </button></h2>
        <div id="faq1" class="accordion-collapse collapse"><div class="accordion-body text-secondary">
            Yes, ${p.title} is currently listed as ${p.status || 'Available'}. Contact us to schedule a visit.
        </div></div>
    </div>
    <div class="accordion-item border-0">
        <h2 class="accordion-header"><button class="accordion-button collapsed fw-bold shadow-none bg-white" type="button" data-bs-toggle="collapse" data-bs-target="#faq2">
            What are the amenities provided?
        </button></h2>
        <div id="faq2" class="accordion-collapse collapse"><div class="accordion-body text-secondary">
            This property features ${p.displayFeatures.slice(0,3).join(', ')} and more.
        </div></div>
    </div>`;
}

/* ========================================================================
   4. GOOGLE SEO SCHEMA (JSON-LD)
   ======================================================================== */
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

/* ========================================================================
   5. INTERACTIONS (Gallery & Contact)
   ======================================================================== */
window.openGallery = (idx) => {
    currentImgIdx = idx;
    updateModalImage();
    new bootstrap.Modal(document.getElementById('galleryModal')).show();
}

window.changeImage = (dir) => {
    currentImgIdx += dir;
    if (currentImgIdx < 0) currentImgIdx = galleryImages.length - 1;
    if (currentImgIdx >= galleryImages.length) currentImgIdx = 0;
    updateModalImage();
}

function updateModalImage() {
    const el = document.getElementById('modalImage');
    if(el) el.src = galleryImages[currentImgIdx];
}

window.contactAgent = (method) => {
    if(!currentProp) return;
    const msg = `Hi, I am interested in ${currentProp.title} (ID: ${currentProp.id}).`;
    
    if (method === 'whatsapp') {
        window.open(`https://wa.me/919779317714?text=${encodeURIComponent(msg)}`, '_blank');
    } else {
        window.open(`tel:+919779317714`);
    }
}
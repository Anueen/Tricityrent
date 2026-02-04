/* assets/js/office-main.js */

let allOfficeData = []; // Store raw data
let currentData = [];   // Store filtered data
let currentType = 'All';
let currentCity = 'All';

document.addEventListener("DOMContentLoaded", function () {
    loadOffices();
});

// 1. FETCH DATA
async function loadOffices() {
    const container = document.getElementById("office-list-container");

    try {
        const response = await fetch('../data/offices.json');
        const dataObj = await response.json();

        // Convert Object to Array for easier filtering
        allOfficeData = Object.values(dataObj);
        currentData = [...allOfficeData]; // Initial state

        renderOffices(currentData);

    } catch (error) {
        console.error(error);
        if (container) {
            container.innerHTML = `<div class="col-12 text-center py-5 text-danger">Failed to load listings. Please try again later.</div>`;
        }
    }
}

// 2. FILTER LOGIC
function filterOffice(category, value) {
    // A. Update UI Active States
    if (category === 'type') {
        currentType = value;
        document.querySelectorAll('.type-card').forEach(c => c.classList.remove('active'));
        const target = document.querySelector(`.type-card[onclick="filterOffice('type', '${value}')"]`);
        if (target) target.classList.add('active');
    }

    if (category === 'city') {
        currentCity = value;
        document.querySelectorAll('.location-pill').forEach(c => c.classList.remove('active'));
        const target = document.querySelector(`.location-pill[onclick="filterOffice('city', '${value}')"]`);
        if (target) target.classList.add('active');
    }

    // B. Filter Data
    currentData = allOfficeData.filter(item => {
        // 1. City Match
        const itemCity = item.location?.city || item.city || "";
        const cityMatch = (currentCity === 'All') || (itemCity === currentCity);

        // 2. Type Match
        let typeMatch = false;
        const itemType = (item.type || "").toLowerCase();
        
        if (currentType === 'All') {
            typeMatch = true;
        } else if (currentType === 'Corporate') {
            // "Corporate" matches Office, IT Park, etc.
            typeMatch = (itemType.includes('office') || itemType.includes('it park'));
        } else {
            // Direct match
            typeMatch = itemType.includes(currentType.toLowerCase());
        }

        return cityMatch && typeMatch;
    });

    // Reset sort dropdown
    const sortDropdown = document.querySelector('select[onchange="sortOffices(this.value)"]');
    if (sortDropdown) sortDropdown.value = 'default';

    renderOffices(currentData);
}

// 3. SORT LOGIC
function sortOffices(criteria) {
    let sorted = [...currentData];

    // Helper: Safely get price as number
    const getPriceVal = (p) => {
        if (!p) return 0;
        if (typeof p === 'number') return p;
        if (typeof p === 'string') {
            if (p.toLowerCase().includes("request")) return 0;
            return parseInt(p.replace(/[^0-9]/g, '')) || 0;
        }
        return 0;
    };

    // Helper: Safely get area as number
    const getAreaVal = (a) => {
        if (!a) return 0;
        return parseInt(String(a).replace(/[^0-9]/g, '')) || 0;
    };

    if (criteria === 'price-asc') {
        // Low to High
        sorted.sort((a, b) => getPriceVal(a.price) - getPriceVal(b.price));
    } else if (criteria === 'price-desc') {
        // High to Low
        sorted.sort((a, b) => getPriceVal(b.price) - getPriceVal(a.price));
    } else if (criteria === 'area-desc') {
        // Large Area to Small
        sorted.sort((a, b) => getAreaVal(b.area) - getAreaVal(a.area));
    }

    renderOffices(sorted);
}

// 4. HELPER: PRICE FORMATTER
function formatOfficePrice(price) {
    if (!price) return '<span class="text-secondary small">On Request</span>';
    
    // If Admin saved "On Request" (String)
    if (typeof price === 'string' && isNaN(price.replace(/,/g, ''))) {
        return `<span class="text-secondary small fw-bold">${price}</span>`;
    }
    
    // If Admin saved Number (e.g. 65000)
    return `<span class="text-success fw-bold fs-5">₹ ${Number(price).toLocaleString('en-IN')}</span>`;
}

// 5. RENDER LOGIC
function renderOffices(properties) {
    const container = document.getElementById("office-list-container");
    const countLabel = document.getElementById("count-label");

    if (!container) return;

    // Update Count
    if (countLabel) countLabel.innerText = `${properties.length} Listings Found`;

    // No Results State
    if (properties.length === 0) {
        container.innerHTML = `
            <div class="col-12 text-center py-5">
                <i class="bi bi-building-slash display-4 text-secondary opacity-50"></i>
                <p class="mt-3 text-secondary">No offices found matching your filters.</p>
                <button class="btn btn-outline-dark btn-sm rounded-pill" onclick="filterOffice('city','All'); filterOffice('type','All')">Reset Filters</button>
            </div>`;
        return;
    }

    let html = "";

    properties.forEach((prop, index) => {
        const carouselId = `officeSlide${index}`;
        
        // Handle Image: Check array 'images' first, then string 'image'
        let displayImg = 'https://via.placeholder.com/400x300?text=No+Image';
        if (prop.images && prop.images.length > 0) displayImg = prop.images[0];
        else if (prop.image) displayImg = prop.image;

        // Features (Max 3)
        const featuresHtml = (prop.features || []).slice(0, 3).map(f =>
            `<span class="badge bg-light text-secondary border fw-normal me-1 mb-1">${f}</span>`
        ).join('');

        // Formatted Price
        const priceHtml = formatOfficePrice(prop.price);
        
        // Location
        const city = prop.location?.city || prop.city || "Unknown";
        const sector = prop.location?.sector || "";

        html += `
        <div class="col-md-6 col-lg-4">
            <div class="card h-100 border-0 rounded-4 shadow-sm overflow-hidden hover-lift">
                
                <!-- Image Area -->
                <div class="position-relative">
                    <img src="${displayImg}" class="d-block w-100" style="height: 220px; object-fit: cover;" alt="${prop.title}">
                    
                    <div class="position-absolute top-0 start-0 m-3 badge bg-white text-dark shadow-sm border">
                        ${prop.type}
                    </div>
                    <div class="position-absolute top-0 end-0 m-3 badge bg-success shadow-sm">
                        ${prop.status || 'Available'}
                    </div>
                </div>

                <!-- Content Area -->
                <div class="card-body p-4 d-flex flex-column">
                    
                    <h5 class="card-title fw-bold mb-1 text-dark text-truncate" title="${prop.title}">${prop.title}</h5>
                    <p class="text-secondary small mb-3">
                        <i class="bi bi-geo-alt-fill text-danger"></i> ${sector ? sector + ', ' : ''}${city}
                    </p>

                    <!-- Specs Row -->
                    <div class="d-flex justify-content-between border-top border-bottom py-2 mb-3 small text-secondary">
                        <span><i class="bi bi-arrows-fullscreen"></i> ${prop.area || 'N/A'}</span>
                        <span><i class="bi bi-check-circle"></i> Verified</span>
                    </div>

                    <!-- Features Tags -->
                    <div class="mb-3">
                        ${featuresHtml}
                    </div>

                    <!-- Price & CTA -->
                    <div class="mt-auto d-flex justify-content-between align-items-center">
                        <div>
                            ${priceHtml}
                        </div>
                        <!-- LINK FIXED: Goes to Details Page -->
                        <a href="/property-details.html?id=${prop.id}" class="btn btn-outline-dark rounded-pill px-3 btn-sm fw-bold">
                            View Details
                        </a>
                    </div>
                </div>
            </div>
        </div>
        `;
    });

    container.innerHTML = html;
}
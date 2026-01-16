// assets/js/main.js


window.addEventListener('scroll', function () {
    const navbar = document.getElementById('mainNavbar');

    if (window.scrollY > 10) {
        navbar.classList.add('shadow-sm');
    } else {
        navbar.classList.remove('shadow-sm');
    }
});


document.addEventListener("scroll", function () {
    const bottomNav = document.getElementById("mobileBottomNav");
    const footer = document.querySelector("footer");

    if (!bottomNav || !footer) return;

    const footerRect = footer.getBoundingClientRect();
    const windowHeight = window.innerHeight;

    if (footerRect.top < windowHeight - 50) {
        bottomNav.classList.add("nav-hidden");
    } else {
        bottomNav.classList.remove("nav-hidden");
    }
});

/* =========================================
   UPDATED ASSETS/JS/MAIN.JS
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {
    const container = document.getElementById("property-list-container");

    if (container) {
        loadProperties();
    }

    async function loadProperties() {
        try {
            // Fetch your properties.json
            const response = await fetch('../data/properties.json');
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

            const propertiesData = await response.json();
            renderProperties(propertiesData);

        } catch (error) {
            console.error(error);
            container.innerHTML = `<p class="text-center text-danger py-5">Error loading data.</p>`;
        }
    }

    function renderProperties(data) {
        let htmlContent = "";

        Object.values(data).forEach((prop, index) => {

            // 1. CREATE THE CONNECTION LINK
            // We use '../property-details.html' to go up from 'properties/' folder to root
            // We pass ?id=PIDxxx AND &type=properties so the detail page knows which JSON to read
            const detailsLink = `../property-details.html?id=${prop.id}&type=properties`;

            // ... (Your existing badge/image logic here) ...
            let badgeClass = 'bg-success';
            if (prop.status && prop.status.toLowerCase().includes('rent')) badgeClass = 'bg-primary';

            const imageList = prop.images || [];
            const carouselId = `carouselProp${index}`;
            const priceDisplay = prop.price || "On Request";

            // Location String
            let locString = prop.location ? `${prop.location.sector || ''}, ${prop.location.city}` : '';

            // Feature Tags
            let featuresHtml = '';
            if (prop.amenities) {
                featuresHtml = prop.amenities.slice(0, 3).map(f =>
                    `<span class="feature-badge"><i class="bi bi-check-circle-fill me-1"></i> ${f}</span>`
                ).join('');
            }

            // ... HTML GENERATION ...
            htmlContent += `
            <div class="col-md-6 col-lg-4">
                <div class="card h-100 border-0 rounded-4 shadow-sm overflow-hidden hover-lift property-list-card">
                    
                    <!-- Image Area (Carousel) -->
                    <div class="position-relative">
                        <div id="${carouselId}" class="carousel slide h-100" data-bs-ride="false">
                            <div class="carousel-inner h-100">
                                ${imageList.map((img, i) => `
                                    <div class="carousel-item ${i === 0 ? 'active' : ''} h-100">
                                        <img src="${img}" class="d-block w-100 h-100 object-fit-cover" alt="Prop">
                                    </div>
                                `).join('')}
                            </div>
                            <!-- Controls logic omitted for brevity, keep yours -->
                        </div>
                        <div class="position-absolute top-0 start-0 m-3 badge ${badgeClass} shadow-sm">
                            ${prop.status}
                        </div>
                    </div>

                    <!-- Content -->
                    <div class="card-body p-4 d-flex flex-column h-100">
                        <div class="mb-2">
                            <h4 class="text-primary fw-bold mb-0">
                                <i class="bi bi-info-circle me-1"></i> ${priceDisplay}
                            </h4>
                        </div>
                        <h5 class="card-title fw-bold mb-2">${prop.title}</h5>
                        <p class="text-secondary small mb-3">
                            <i class="bi bi-geo-alt-fill text-success me-1"></i> ${locString}
                        </p>

                        <div class="d-flex flex-wrap gap-2 mb-4">
                            ${featuresHtml}
                        </div>

                        <div class="mt-auto pt-3 border-top d-flex gap-3">
                            
                            <!-- THIS IS THE CONNECTED BUTTON -->
                            <a href="${detailsLink}" class="btn btn-outline-dark w-100 fw-bold rounded-pill">
                                View Details
                            </a>

                            <a href="tel:+919876543210" class="btn btn-success w-100 fw-bold rounded-pill">
                                Call for Info
                            </a>
                        </div>
                    </div>
                </div>
            </div>
            `;
        });

        container.innerHTML = htmlContent;

        // Init Carousels
        const carousels = document.querySelectorAll('.carousel');
        carousels.forEach(c => new bootstrap.Carousel(c, { interval: false }));
    }
});
document.addEventListener("DOMContentLoaded", function () {
    const container = document.getElementById("apartment-list-container");

    if (container) {
        loadApartments();
    }

    async function loadApartments() {
        try {
            // Note: Adjust path based on where HTML file is located. 
            // If HTML is in Apartment/index.html, use ../data/apartments.json
            const response = await fetch('../data/apartments.json');
            const data = await response.json();
            renderApartments(data);
        } catch (error) {
            console.error(error);
        }
    }

    function renderApartments(data) {
        let html = "";

        Object.values(data).forEach(apt => {

            // 1. Create Link to Details Page
            // We pass ID and SOURCE so the details page knows which JSON to read
            const detailsLink = `/property/${apt.id}?type=apartments`;

            html += `
            <div class="col-md-6 col-lg-4">
                <div class="card h-100 border-0 rounded-4 shadow-sm overflow-hidden hover-lift">
                    <div class="position-relative">
                        <img src="${apt.image}" class="card-img-top property-img-height" alt="${apt.title}" style="height:250px; object-fit:cover;">
                        <span class="badge bg-white text-dark position-absolute top-0 end-0 m-3 fw-bold">${apt.price}</span>
                        <span class="badge bg-success position-absolute bottom-0 start-0 m-3">${apt.status}</span>
                    </div>
                    <div class="card-body p-4">
                        <h5 class="fw-bold mb-1 text-truncate">${apt.title}</h5>
                        <p class="text-secondary small mb-3"><i class="bi bi-geo-alt-fill text-success"></i> ${apt.location.sector}, ${apt.location.city}</p>
                        
                        <div class="d-flex gap-2 mb-3">
                            ${apt.features.slice(0, 2).map(f => `<span class="badge bg-light text-secondary border fw-normal">${f}</span>`).join('')}
                        </div>

                        <!-- THE LINK -->
                        <a href="${detailsLink}" class="btn btn-outline-success w-100 rounded-pill fw-bold">Call to Enquire</a>
                    </div>
                </div>
            </div>
            `;
        });

        container.innerHTML = html;
    }
});
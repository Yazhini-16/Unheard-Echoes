
document.addEventListener('DOMContentLoaded', function() {
    fetchData();
});

async function fetchData() {
    try {
        const response = await fetch('/api/data');
        const data = await response.json();
        displayData(data);
    } catch (error) {
        console.error('Error fetching data:', error);
        document.getElementById('content').innerHTML = '<p>Error loading content.</p>';
    }
}

function displayData(data) {
    const contentDiv = document.getElementById('content');
    let html = `<h2>${data.title}</h2>`;
    html += `<p>${data.description}</p>`;
    
    if (data.items && data.items.length > 0) {
        html += '<div class="echoes">';
        data.items.forEach(item => {
            html += `
                <div class="echo-item">
                    <h3>${item.name}</h3>
                    <p>${item.content}</p>
                </div>
            `;
        });
        html += '</div>';
    }
    
    contentDiv.innerHTML = html;
}

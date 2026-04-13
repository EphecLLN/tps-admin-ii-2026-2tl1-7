const API_URL = window.location.origin;

async function getTime() {
    const response = await fetch(`${API_URL}/api/misc/time`);
    const data = await response.json();
    document.getElementById('result').innerHTML = `<pre>Heure: ${JSON.stringify(data, null, 2)}</pre>`;
}

async function heavyComputation() {
    const start = Date.now();
    const response = await fetch(`${API_URL}/api/misc/heavy?name=test`);
    const data = await response.json();
    const time = Date.now() - start;
    document.getElementById('result').innerHTML = `<pre>Calcul lourd (${time}ms):\n${JSON.stringify(data, null, 2)}</pre>`;
}

async function addProduct() {
    const name = prompt("Nom du produit:");
    const response = await fetch(`${API_URL}/api/products/`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: name})
    });
    const data = await response.json();
    document.getElementById('result').innerHTML = `<pre>Produit ajouté: ${JSON.stringify(data, null, 2)}</pre>`;
}

async function getLastProduct() {
    const start = Date.now();
    const response = await fetch(`${API_URL}/api/products/last`);
    const data = await response.json();
    const time = Date.now() - start;
    document.getElementById('result').innerHTML = `<pre>Dernier produit (${time}ms):\n${JSON.stringify(data, null, 2)}</pre>`;
}

async function getOrders() {
    const response = await fetch(`${API_URL}/api/orders`);
    const data = await response.json();
    document.getElementById('result').innerHTML = `<pre>Commandes: ${JSON.stringify(data, null, 2)}</pre>`;
}

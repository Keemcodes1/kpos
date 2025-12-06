document.addEventListener('DOMContentLoaded', () => {
    const productList = document.getElementById('productList');
    const productSearch = document.getElementById('productSearch');
    const cartTableBody = document.getElementById('cartTableBody');
    const cartSubtotalEl = document.getElementById('cartSubtotal');
    const cartTotalEl = document.getElementById('cartTotal');
    const btnCheckout = document.getElementById('btnCheckout');
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    let products = [];
    let cart = [];

    // 1. Fetch Products
    async function fetchProducts(query = '') {
        try {
            const url = query ? `/api/products/?search=${query}` : '/api/products/';
            const res = await fetch(url);
            const data = await res.json();
            products = data.results ? data.results : data; // Handle pagination vs list
            renderProducts(products);
        } catch (err) {
            console.error(err);
            productList.innerHTML = '<p style="color:red">Failed to load products.</p>';
        }
    }

    // 2. Render Products
    function renderProducts(items) {
        productList.innerHTML = '';
        if (items.length === 0) {
            productList.innerHTML = '<p>No products found.</p>';
            return;
        }

        items.forEach(p => {
            const el = document.createElement('div');
            el.className = 'card';
            el.style = 'margin-bottom:0; padding: 10px; cursor: pointer; transition: transform 0.1s;';
            el.onmouseover = () => el.style.transform = 'scale(1.02)';
            el.onmouseout = () => el.style.transform = 'scale(1)';
            el.onclick = () => addToCart(p);

            el.innerHTML = `
                <div style="font-weight: bold; font-size: 0.9rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${p.name}</div>
                <div style="color: grey; font-size: 0.8rem;">SKU: ${p.sku}</div>
                <div style="color: #6366f1; font-weight: bold; margin-top: 5px;">${p.selling_price}</div>
                <div style="font-size: 0.7rem; color: ${p.stock_quantity > 5 ? 'green' : 'red'};">Stock: ${p.stock_quantity}</div>
            `;
            productList.appendChild(el);
        });
    }

    // 3. Cart Logic
    function addToCart(product) {
        const existing = cart.find(i => i.id === product.id);
        if (existing) {
            if (existing.qty < product.stock_quantity) {
                existing.qty++;
            } else {
                alert('Not enough stock!');
            }
        } else {
            if (product.stock_quantity > 0) {
                cart.push({ ...product, qty: 1 });
            } else {
                alert('Out of stock!');
            }
        }
        renderCart();
    }

    function removeFromCart(id) {
        cart = cart.filter(i => i.id !== id);
        renderCart();
    }

    function updateQty(id, change) {
        const item = cart.find(i => i.id === id);
        if (item) {
            const newQty = item.qty + change;
            if (newQty > 0 && newQty <= item.stock_quantity) {
                item.qty = newQty;
                renderCart();
            }
        }
    }

    // 3.5 Recalculate Totals
    function recalculateTotals() {
        let subtotal = 0;
        cart.forEach(item => {
            subtotal += parseFloat(item.selling_price) * item.qty;
        });

        const discount = parseFloat(document.getElementById('discountInput').value) || 0;
        const applyVat = document.getElementById('vatToggle').checked;

        // Logic: VAT is applied on (subtotal - discount)
        const taxableAmount = Math.max(0, subtotal - discount);
        const vatAmount = applyVat ? (taxableAmount * 0.18) : 0;
        const total = taxableAmount + vatAmount;

        document.getElementById('cartSubtotal').textContent = subtotal.toFixed(2);
        document.getElementById('cartTax').textContent = vatAmount.toFixed(2);
        document.getElementById('cartTotal').textContent = total.toFixed(2);

        return { subtotal, discount, vatAmount, total };
    }

    // Event Listeners for Totals
    document.getElementById('discountInput').addEventListener('input', recalculateTotals);
    document.getElementById('vatToggle').addEventListener('change', recalculateTotals);

    function renderCart() {
        cartTableBody.innerHTML = '';

        cart.forEach(item => {
            const itemTotal = parseFloat(item.selling_price) * item.qty;
            const row = document.createElement('tr');
            row.innerHTML = `
                <td style="padding: 5px;">
                    <div style="font-weight: bold; font-size: 0.8rem;">${item.name}</div>
                    <small style="color:grey">${item.selling_price}</small>
                </td>
                <td style="padding: 5px;">
                    <div style="display: flex; align-items: center; gap: 5px;">
                        <button onclick="updateCartQty(${item.id}, -1)" style="padding:0 5px; cursor:pointer;">-</button>
                        <span>${item.qty}</span>
                        <button onclick="updateCartQty(${item.id}, 1)" style="padding:0 5px; cursor:pointer;">+</button>
                    </div>
                </td>
                <td style="padding: 5px; text-align: right;">${itemTotal.toFixed(2)}</td>
                <td style="padding: 5px;">
                    <button onclick="removeCartItem(${item.id})" style="color: red; border:none; background:none; cursor:pointer;">&times;</button>
                </td>
            `;
            cartTableBody.appendChild(row);
        });

        recalculateTotals();
    }

    // Expose functions to window for onclick handlers
    window.updateCartQty = updateQty;
    window.removeCartItem = removeFromCart;

    // 4. Checkout Logic
    btnCheckout.onclick = async () => {
        if (cart.length === 0) return alert('Cart is empty');
        if (!confirm('Process Sale?')) return;

        try {
            const totals = recalculateTotals();
            const items = cart.map(i => ({ product: i.id, quantity: i.qty, price: i.selling_price }));

            const payload = {
                user: 1, // Warning: Hardcoded for now
                payment_method: 'cash',
                total_amount: totals.total,
                vat_amount: totals.vatAmount,
                discount_amount: totals.discount,
                items: items
            };

            const res = await fetch('/api/sales/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify(payload)
            });

            const data = await res.json();

            if (res.ok) {
                // Redirect to Payment Page
                window.location.href = `/sales/${data.id}/payment/`;
            } else {
                alert('Error: ' + JSON.stringify(data));
            }
        } catch (e) {
            console.error(e);
            alert('Checkout failed');
        }
    };

    // 5. Search Listener
    let debounceTimer;
    productSearch.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            fetchProducts(e.target.value);
        }, 300);
    });

    // Initial Load
    fetchProducts();
});

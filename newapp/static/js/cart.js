function updateCart(itemId, action, element) {
    fetch("/update-cart/", {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-CSRFToken": getCookie("csrftoken")
        },
        body: `item_id=${itemId}&action=${action}`
    })
    .then(res => res.json())
    .then(data => {
        if (data.removed) {
            element.closest(".cart-item").remove();
        } else {
            element.parentElement.querySelector(".quantity").innerText = data.quantity;
            element.closest(".cart-item").querySelector(".total").innerText = data.total_price;
        }
        location.reload(); // simple refresh for total
    });
}


document.querySelectorAll(".increase").forEach(btn => {
    btn.onclick = () => {
        const item = btn.closest(".cart-item");
        updateCart(item.dataset.id, "increase", btn);
    }
});

document.querySelectorAll(".decrease").forEach(btn => {
    btn.onclick = () => {
        const item = btn.closest(".cart-item");
        updateCart(item.dataset.id, "decrease", btn);
    }
});

document.querySelectorAll(".remove").forEach(btn => {
    btn.onclick = () => {
        const item = btn.closest(".cart-item");

        fetch("/remove-item/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": getCookie("csrftoken")
            },
            body: `item_id=${item.dataset.id}`
        })
        .then(() => item.remove());
    }
});


// CSRF helper
function getCookie(name) {
    let cookieValue = null;
    document.cookie.split(';').forEach(cookie => {
        if (cookie.trim().startsWith(name + '=')) {
            cookieValue = cookie.split('=')[1];
        }
    });
    return cookieValue;
}
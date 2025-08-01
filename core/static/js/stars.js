document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".container-stars").forEach(container => {
        const stars = container.querySelectorAll(".star");
        const ratingInput = container.querySelector("input.rating-value");

        stars.forEach((star, index) => {
            star.addEventListener("mouseover", () => highlightStars(stars, index));
            star.addEventListener("mouseleave", () => highlightStars(stars, rating - 1));
            star.addEventListener("click", () => {
            const rating = index + 1;
             ratingInput.value = rating;
            console.log("Rating enviado:", rating);
                highlightStars(stars, index);
            });
        });

        function highlightStars(starsList, index) {
            starsList.forEach((star, i) => {
                star.classList.toggle("hover", i <= index);
            });
        }
    });
});



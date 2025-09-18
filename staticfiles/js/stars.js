document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".container-stars").forEach(container => {
        const stars = container.querySelectorAll(".star");
        const ratingInput = container.querySelector("input.rating-value");

        // valor selecionado (inicializa com o valor do input ou 0)
        let selectedRating = parseInt(ratingInput.value) || 0;
        // se já existe um rating, trava para que hover não altere
        let locked = selectedRating > 0;

        // aplica visual inicial caso já tenha valor
        highlightStars(stars, selectedRating - 1);

        stars.forEach((star, index) => {
            // hover mostra até a estrela atual somente se não estiver "locked"
            star.addEventListener("mouseover", () => {
                if (!locked) highlightStars(stars, index);
            });

            // ao sair do hover, volta para o que foi selecionado (se não locked)
            star.addEventListener("mouseleave", () => {
                if (!locked) highlightStars(stars, selectedRating - 1);
            });

            // click define o rating selecionado; se clicar na mesma estrela novamente, zera e "destrava"
            star.addEventListener("click", () => {
                const clickedValue = index + 1;
                if (selectedRating === clickedValue) {
                    // mesma estrela: reset
                    selectedRating = 0;
                    ratingInput.value = 0;
                    locked = false;
                    highlightStars(stars, -1);
                    console.log("Rating resetado");
                } else {
                    // nova seleção: define e trava
                    selectedRating = clickedValue;
                    ratingInput.value = selectedRating;
                    locked = true;
                    highlightStars(stars, index);
                    console.log("Rating enviado:", selectedRating);
                }
            });
        });

        function highlightStars(starsList, index) {
            starsList.forEach((star, i) => {
                star.classList.toggle("hover", i <= index);
            });
        }
    });
});
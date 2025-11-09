
document.addEventListener("DOMContentLoaded", function () {
    const imageInput = document.querySelector('input[name="image"]');
    const preview = document.getElementById("image-preview");

    imageInput.addEventListener("change", function () {
        const file = this.files[0];
        if (file) {
            const reader = new FileReader();

            reader.onload = function (e) {
                preview.setAttribute("src", e.target.result);
                preview.style.display = "block";
            };

            reader.readAsDataURL(file);
        } else {
            preview.style.display = "none";
            preview.setAttribute("src", "#");
        }
    });
});

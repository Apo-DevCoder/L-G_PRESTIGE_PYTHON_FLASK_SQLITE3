/* =========================================================
   SANDWICH MENU — GESTION COMPLÈTE
   =========================================================
   - Ouverture / fermeture au clic sur le bouton sandwich
   - Fermeture au clic sur un lien du menu
   - Fermeture au clic en dehors du menu
   - Fermeture avec la touche Échap
   - Fermeture automatique si on repasse en desktop (> 768px)
   - Aria-expanded mis à jour pour l'accessibilité
   ========================================================= */

(function () {
    "use strict";

    // ---------------------------------------------------------
    // Références DOM
    // ---------------------------------------------------------
    const menu = document.getElementById("sandwich-menu");
    const button = document.querySelector(".sandwich-button button");

    // Si le menu ou le bouton n'existent pas sur la page, on arrête.
    if (!menu || !button) return;

    // ---------------------------------------------------------
    // Fonctions utilitaires
    // ---------------------------------------------------------

    /** Ouvre le menu */
    function openMenu() {
        menu.classList.add("active");
        button.setAttribute("aria-expanded", "true");
    }

    /** Ferme le menu */
    function closeMenu() {
        menu.classList.remove("active");
        button.setAttribute("aria-expanded", "false");
    }

    /** Bascule l'état du menu */
    function toggleMenu() {
        if (menu.classList.contains("active")) {
            closeMenu();
        } else {
            openMenu();
        }
    }

    // ---------------------------------------------------------
    // Expose toggleMenu globalement pour l'attribut onclick du HTML
    // (le HTML utilise onclick="toggleMenu()")
    // ---------------------------------------------------------
    window.toggleMenu = toggleMenu;

    // ---------------------------------------------------------
    // Accessibilité : état initial
    // ---------------------------------------------------------
    button.setAttribute("aria-expanded", "false");
    button.setAttribute("aria-controls", "sandwich-menu");
    menu.setAttribute("aria-hidden", "true");

    // Met à jour aria-hidden à chaque changement de classe
    const observer = new MutationObserver(() => {
        const isOpen = menu.classList.contains("active");
        menu.setAttribute("aria-hidden", isOpen ? "false" : "true");
    });
    observer.observe(menu, { attributes: true, attributeFilter: ["class"] });

    // ---------------------------------------------------------
    // Fermeture au clic sur un lien du menu
    // ---------------------------------------------------------
    menu.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => {
            closeMenu();
        });
    });

    // ---------------------------------------------------------
    // Fermeture au clic en dehors du menu et du bouton
    // ---------------------------------------------------------
    document.addEventListener("click", (event) => {
        if (!menu.classList.contains("active")) return;

        const clickedInsideMenu = menu.contains(event.target);
        const clickedOnButton = button.contains(event.target);

        if (!clickedInsideMenu && !clickedOnButton) {
            closeMenu();
        }
    });

    // ---------------------------------------------------------
    // Fermeture avec la touche Échap
    // ---------------------------------------------------------
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && menu.classList.contains("active")) {
            closeMenu();
            button.focus();
        }
    });

    // ---------------------------------------------------------
    // Fermeture automatique si on repasse en desktop (> 768px)
    // ---------------------------------------------------------
    const desktopQuery = window.matchMedia("(min-width: 769px)");

    function handleDesktopChange(e) {
        if (e.matches) {
            closeMenu();
        }
    }

    if (desktopQuery.addEventListener) {
        desktopQuery.addEventListener("change", handleDesktopChange);
    } else {
        // Fallback pour les anciens navigateurs
        desktopQuery.addListener(handleDesktopChange);
    }
})();
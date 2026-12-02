(function () {
    const overlays = document.querySelectorAll('.modal-overlay');
    const body = document.body;
    let lastFocused = null;

    function openModal(id) {
        const overlay = document.getElementById(id);
        if (!overlay) return;
        lastFocused = document.activeElement;

        // Ferme toute autre modale ouverte
        overlays.forEach(o => {
            if (o !== overlay) o.classList.remove('active');
        });

        overlay.classList.add('active');
        body.classList.add('modal-open');

        // Focus sur le premier champ du formulaire
        const firstField = overlay.querySelector('input, button');
        if (firstField) setTimeout(() => firstField.focus(), 60);
    }

    function closeModal(overlay) {
        if (!overlay) return;
        overlay.classList.remove('active');
        if (!document.querySelector('.modal-overlay.active')) {
            body.classList.remove('modal-open');
        }
        if (lastFocused) lastFocused.focus();
    }

    function closeAll() {
        overlays.forEach(o => o.classList.remove('active'));
        body.classList.remove('modal-open');
    }

    // Ouverture via data-modal-open
    document.querySelectorAll('[data-modal-open]').forEach(btn => {
        btn.addEventListener('click', () => openModal(btn.dataset.modalOpen));
    });

    // Fermeture
    document.querySelectorAll('[data-modal-close]').forEach(btn => {
        btn.addEventListener('click', () => closeModal(btn.closest('.modal-overlay')));
    });

    // Clic sur l'overlay (hors contenu) = fermeture
    overlays.forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) closeModal(overlay);
        });
    });

    // Échap pour fermer
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') closeAll();
    });

    // Bascule connexion <-> inscription
    document.querySelectorAll('[data-modal-switch]').forEach(btn => {
        btn.addEventListener('click', () => {
            closeAll();
            openModal(btn.dataset.modalSwitch);
        });
    });
})();
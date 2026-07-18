/**
 * AntigravityEdu Front-End Interactivity Script
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Auto-fade Django alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getInstance(alert) || new bootstrap.Alert(alert);
            if (bsAlert) {
                // Smooth fade effect
                alert.classList.remove('show');
                alert.classList.add('fade');
                // Remove from DOM after transition
                setTimeout(() => alert.remove(), 150);
            }
        }, 5000);
    });

    // 2. Allow clicking the entire choice card container to select the option
    const choiceCards = document.querySelectorAll('.custom-check, .custom-radio-btn');
    choiceCards.forEach(card => {
        card.addEventListener('click', (e) => {
            const input = card.querySelector('input[type="radio"]');
            if (input && e.target !== input) {
                input.checked = true;
                // Trigger change event to refresh styles
                input.dispatchEvent(new Event('change', { bubbles: true }));
            }
        });
    });

    // 3. Highlight selected option cards visually
    const examForms = document.querySelectorAll('#exam-form, #exam-form-bootstrap');
    examForms.forEach(form => {
        const radios = form.querySelectorAll('input[type="radio"]');
        
        const updateRadioHighlights = () => {
            radios.forEach(radio => {
                const parentCard = radio.closest('.custom-check, .custom-radio-btn');
                if (parentCard) {
                    if (radio.checked) {
                        parentCard.style.borderColor = 'var(--primary-color)';
                        parentCard.style.backgroundColor = 'var(--primary-light)';
                    } else {
                        parentCard.style.borderColor = 'rgba(0, 0, 0, 0.08)';
                        parentCard.style.backgroundColor = '';
                    }
                }
            });
        };

        // Attach listeners to all radios
        radios.forEach(radio => {
            radio.addEventListener('change', updateRadioHighlights);
        });

        // Initialize state
        updateRadioHighlights();

        // 4. Form Submission Confirmation and Validation (Empty Submission Check)
        form.addEventListener('submit', (e) => {
            const questions = form.querySelectorAll('[id^="question-block-"], [id^="q-box-"]');
            let unansweredCount = 0;

            questions.forEach(qBlock => {
                const checkedRadio = qBlock.querySelector('input[type="radio"]:checked');
                if (!checkedRadio) {
                    unansweredCount++;
                    qBlock.style.borderColor = 'var(--danger-color)';
                    qBlock.style.backgroundColor = 'var(--danger-light)';
                } else {
                    qBlock.style.borderColor = '';
                    qBlock.style.backgroundColor = '';
                }
            });

            if (unansweredCount > 0) {
                e.preventDefault();
                alert(`Warning: You have left ${unansweredCount} question(s) unanswered. Please answer all questions before submitting.`);
                return;
            }

            const confirmSubmit = confirm("Are you sure you want to submit your exam answers? You cannot change them after submission.");
            if (!confirmSubmit) {
                e.preventDefault();
            }
        });
    });
});

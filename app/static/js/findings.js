(() => {
    "use strict";

    // Legacy fallback for HTTP by VM IP. Browser support is not guaranteed.
    function copyWithLegacyApi(text) {
        const previousFocus = document.activeElement;
        const selection = window.getSelection();
        const ranges = [];
        if (selection) {
            for (let i = 0; i < selection.rangeCount; i += 1) {
                ranges.push(selection.getRangeAt(i).cloneRange());
            }
        }
        const field = document.createElement("textarea");
        field.value = text;
        field.readOnly = true;
        field.setAttribute("aria-label", "Task ID clipboard helper");
        Object.assign(field.style, {
            position: "fixed",
            top: "0",
            left: "-9999px",
            width: "1px",
            height: "1px",
            opacity: "0"
        });
        document.body.appendChild(field);
        try {
            field.focus({ preventScroll: true });
            field.select();
            field.setSelectionRange(0, field.value.length);
            if (!document.execCommand("copy")) {
                throw new Error("Clipboard copy was blocked.");
            }
        } finally {
            field.remove();
            if (previousFocus && typeof previousFocus.focus === "function") {
                previousFocus.focus({ preventScroll: true });
            }
            if (selection && ranges.length) {
                selection.removeAllRanges();
                for (const range of ranges) selection.addRange(range);
            }
        }
    }

    async function copyText(text) {
        if (window.isSecureContext && navigator.clipboard &&
            typeof navigator.clipboard.writeText === "function") {
            try {
                await navigator.clipboard.writeText(text);
                return;
            } catch (_) {
                // Try the legacy API if the browser denied the modern API.
            }
        }
        copyWithLegacyApi(text);
    }

    const pending = new WeakSet();
    const feedbackTimers = new WeakMap();

    document.addEventListener("click", async (event) => {
        if (!(event.target instanceof Element)) return;
        const button = event.target.closest(".task-copy-button");
        if (!button || button.disabled || pending.has(button)) return;
        const box = button.closest(".task-meta-box");
        const status = box ? box.querySelector(".task-copy-status") : null;
        if (!status) return;
        const taskId = (button.dataset.taskId || "").trim();
        if (!taskId) {
            status.textContent = "No task ID available.";
            status.dataset.state = "error";
            return;
        }
        const oldTimer = feedbackTimers.get(button);
        if (oldTimer !== undefined) window.clearTimeout(oldTimer);
        pending.add(button);
        button.setAttribute("aria-busy", "true");
        status.textContent = "";
        delete status.dataset.state;
        try {
            await copyText(taskId);
            status.textContent = "Task ID copied.";
            status.dataset.state = "success";
            button.title = "Task ID copied";
            feedbackTimers.set(button, window.setTimeout(() => {
                status.textContent = "";
                delete status.dataset.state;
                button.title = "Copy task ID";
                feedbackTimers.delete(button);
            }, 3000));
        } catch (_) {
            status.textContent = "Copy blocked by browser. Try HTTPS or localhost via SSH tunnel.";
            status.dataset.state = "error";
            button.title = "Copy task ID";
        } finally {
            pending.delete(button);
            button.removeAttribute("aria-busy");
        }
    });
})();


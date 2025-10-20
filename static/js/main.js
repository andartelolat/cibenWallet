document.addEventListener("alpine:init", () => {
    Alpine.data("cibenTheme", () => ({
        isDark: false,
        init() {
            const stored = localStorage.getItem("ciben-theme");
            if (stored) {
                this.isDark = stored === "dark";
            } else if (window.matchMedia("(prefers-color-scheme: dark)").matches) {
                this.isDark = true;
            }
            this.apply();
        },
        toggleTheme() {
            this.isDark = !this.isDark;
            this.apply();
        },
        apply() {
            document.documentElement.classList.toggle("dark", this.isDark);
            localStorage.setItem("ciben-theme", this.isDark ? "dark" : "light");
        },
        navActive(current, target) {
            return current === target ? "text-white font-semibold" : "opacity-80 hover:opacity-100";
        }
    }));

    Alpine.data("toaster", (initialToasts) => ({
        toasts: [],
        init() {
            this.toasts = (initialToasts || []).map((toast, index) => ({
                id: index + 1,
                category: toast[0],
                message: toast[1],
                visible: true
            }));
            this.toasts.forEach((toast) => {
                setTimeout(() => this.dismiss(toast.id), 4000);
            });
        },
        toastClass(category) {
            const base = "bg-white/10 border-white/20";
            const palette = {
                success: "from-emerald-500/40 to-emerald-600/40 text-emerald-100",
                danger: "from-red-500/40 to-red-600/40 text-red-100",
                warning: "from-amber-500/40 to-amber-600/40 text-amber-100",
                info: "from-slate-500/40 to-slate-600/40 text-slate-100"
            };
            return `${base} bg-gradient-to-br ${palette[category] || palette.info}`;
        },
        dismiss(id) {
            const toast = this.toasts.find((t) => t.id === id);
            if (!toast) return;
            toast.visible = false;
            setTimeout(() => {
                this.toasts = this.toasts.filter((t) => t.id !== id);
            }, 300);
        }
    }));
});

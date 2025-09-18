// ✅ Configurações dos particles por tema
const particleConfigs = {
  default: {
    particles: {
      number: { value: 96, density: { enable: true, value_area: 800 } },
      color: { value: "#fdbb3e" },
      shape: { type: "circle", stroke: { width: 1, color: "#fdbb3e" } },
      opacity: { value: 0.2873, random: true },
      size: { value: 2, random: true, anim: { enable: true, speed: 43.58, size_min: 1.5, sync: true } },
      line_linked: { enable: true, distance: 95.78, color: "#0099ff", opacity: 0.6385, width: 2.075 },
      move: { enable: true, speed: 5, direction: "none", out_mode: "out" }
    },
    interactivity: {
      detect_on: "window",
      events: { onhover: { enable: true, mode: "repulse" }, onclick: { enable: false, mode: "push" }, resize: true },
      modes: { repulse: { distance: 100, duration: 0.4 } }
    },
    retina_detect: true
  },
  
  blood: {
    particles: {
      number: { value: 96, density: { enable: true, value_area: 800 } },
      color: { value: "#2f2f2f" },
      shape: { type: "circle", stroke: { width: 1, color: "#2f2f2f" } },
      opacity: { value: 0.2873, random: true },
      size: { value: 2, random: true, anim: { enable: true, speed: 43.58, size_min: 1.5, sync: true } },
      line_linked: { enable: true, distance: 95.78, color: "#610c0c", opacity: 0.6385, width: 2.075 },
      move: { enable: true, speed: 5, direction: "none", out_mode: "out" }
    },
    interactivity: {
      detect_on: "window",
      events: { onhover: { enable: true, mode: "repulse" }, onclick: { enable: false, mode: "push" }, resize: true },
      modes: { repulse: { distance: 100, duration: 0.4 } }
    },
    retina_detect: true
  },

  neon: {
    particles: {
      number: { value: 96, density: { enable: true, value_area: 800 } },
      color: { value: "#b408a3" },
      shape: { type: "circle", stroke: { width: 1, color: "#b408a3" } },
      opacity: { value: 0.2873, random: true },
      size: { value: 2, random: true, anim: { enable: true, speed: 43.58, size_min: 1.5, sync: true } },
      line_linked: { enable: true, distance: 95.78, color: "#1a08b4", opacity: 0.6385, width: 2.075 },
      move: { enable: true, speed: 5, direction: "none", out_mode: "out" }
    },
    interactivity: {
      detect_on: "window",
      events: { onhover: { enable: true, mode: "repulse" }, onclick: { enable: false, mode: "push" }, resize: true },
      modes: { repulse: { distance: 100, duration: 0.4 } }
    },
    retina_detect: true
  },

  fire: {
    particles: {
      number: { value: 96, density: { enable: true, value_area: 800 } },
      color: { value: "#ea2f0e" },
      shape: { type: "circle", stroke: { width: 1, color: "#ea2f0e" } },
      opacity: { value: 0.2873, random: true },
      size: { value: 2, random: true, anim: { enable: true, speed: 43.58, size_min: 1.5, sync: true } },
      line_linked: { enable: true, distance: 95.78, color: "#ff9e28", opacity: 0.6385, width: 2.075 },
      move: { enable: true, speed: 5, direction: "none", out_mode: "out" }
    },
    interactivity: {
      detect_on: "window",
      events: { onhover: { enable: true, mode: "repulse" }, onclick: { enable: false, mode: "push" }, resize: true },
      modes: { repulse: { distance: 100, duration: 0.4 } }
    },
    retina_detect: true
  },

  ocean: {
    particles: {
      number: { value: 96, density: { enable: true, value_area: 800 } },
      color: { value: "#5c9bf4" },
      shape: { type: "circle", stroke: { width: 1, color: "#5c9bf4" } },
      opacity: { value: 0.2873, random: true },
      size: { value: 2, random: true, anim: { enable: true, speed: 43.58, size_min: 1.5, sync: true } },
      line_linked: { enable: true, distance: 95.78, color: "#bed9fe", opacity: 0.6385, width: 2.075 },
      move: { enable: true, speed: 5, direction: "none", out_mode: "out" }
    },
    interactivity: {
      detect_on: "window",
      events: { onhover: { enable: true, mode: "repulse" }, onclick: { enable: false, mode: "push" }, resize: true },
      modes: { repulse: { distance: 100, duration: 0.4 } }
    },
    retina_detect: true
  },

  forest: {
    particles: {
      number: { value: 96, density: { enable: true, value_area: 800 } },
      color: { value: "#04a85c" },
      shape: { type: "circle", stroke: { width: 1, color: "#04a85c" } },
      opacity: { value: 0.2873, random: true },
      size: { value: 2, random: true, anim: { enable: true, speed: 43.58, size_min: 1.5, sync: true } },
      line_linked: { enable: true, distance: 95.78, color: "#023f21", opacity: 0.6385, width: 2.075 },
      move: { enable: true, speed: 5, direction: "none", out_mode: "out" }
    },
    interactivity: {
      detect_on: "window",
      events: { onhover: { enable: true, mode: "repulse" }, onclick: { enable: false, mode: "push" }, resize: true },
      modes: { repulse: { distance: 100, duration: 0.4 } }
    },
    retina_detect: true
  },
};

document.querySelectorAll('.circle').forEach(circle => {
  circle.addEventListener('click', () => {
    const theme = circle.getAttribute('data-theme');
    if (theme === "glassphorm") {
      document.getElementById("particles-js").style.display = 'none'
      document.documentElement.setAttribute('data-theme', theme);
      localStorage.setItem('theme', theme);
      return;
    }
    document.getElementById("particles-js").style.display = 'block'
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
    particlesJS("particles-js", particleConfigs[theme]);
  });
});

try {
    particlesJS("particles-js", particleConfigs[theme]);
} catch (error) {
  particlesJS("particles-js", particleConfigs.default);
}

const savedTheme = localStorage.getItem('theme') || 'default';
document.documentElement.setAttribute('data-theme', savedTheme);
particlesJS("particles-js", particleConfigs[savedTheme]);

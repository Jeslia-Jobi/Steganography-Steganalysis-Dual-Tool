const activeTab = document.body.dataset.activeTab || "embed";
const buttons = Array.from(document.querySelectorAll("[data-tab-target]"));
const panels = Array.from(document.querySelectorAll("[data-tab-panel]"));

function setActiveTab(tabName) {
  buttons.forEach((button) => {
    button.classList.toggle("is-active", button.dataset.tabTarget === tabName);
  });

  panels.forEach((panel) => {
    panel.classList.toggle("is-active", panel.dataset.tabPanel === tabName);
  });
}

buttons.forEach((button) => {
  button.addEventListener("click", () => setActiveTab(button.dataset.tabTarget));
});

setActiveTab(activeTab);

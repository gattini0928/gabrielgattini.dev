const menubar = document.getElementById("menu-bar");
const navbarMobile = document.getElementById("navbar-mobile");

const feedbackForm = document.getElementById("container-feedback");
const bugReportForm = document.getElementById("container-bug-report");
const notificationModal = document.getElementById("patch-notes");

if (menubar && navbarMobile) {
  menubar.addEventListener("click", () => {
  const isOpen = navbarMobile.style.display === "flex";
  navbarMobile.style.display = isOpen ? "none" : "flex";

  if (!isOpen) {
      if (feedbackForm) feedbackForm.style.display = "none";
      if (bugReportForm) bugReportForm.style.display = "none";
      if (notificationModal) notificationModal.style.display = "none";
  }
  });
}







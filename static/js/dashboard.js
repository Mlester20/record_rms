// ==============================
// dashboard.js (SAFE UPGRADE + MOVE FILE SUPPORT)
// ==============================

let currentPath = "";

// Elements
const filesGrid = document.getElementById("files-grid");
const foldersGrid = document.getElementById("folders-grid");
const breadcrumb = document.getElementById("breadcrumb");
const backBtn = document.getElementById("back-btn");

const btnNew = document.getElementById("btn-new");
const btnUpload = document.getElementById("btn-upload");
const modal = document.getElementById("new-folder-modal");
const closeBtn = modal.querySelector(".close-btn");
const confirmBtn = document.getElementById("create-folder-confirm");
const folderInput = document.getElementById("new-folder-name");

// -----------------------------
// Toast
// -----------------------------
let toastContainer = document.getElementById("toast-container");
if (!toastContainer) {
  toastContainer = document.createElement("div");
  toastContainer.id = "toast-container";
  document.body.appendChild(toastContainer);
}

function showToast(message, type = "success", duration = 3000) {
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  toastContainer.appendChild(toast);
  setTimeout(() => toast.remove(), duration + 400);
}

// -----------------------------
// Move File Modal
// -----------------------------
let moveTarget = null;
const moveModal = document.getElementById("move-modal");
const moveCloseBtn = moveModal.querySelector(".move-close");
const moveSelect = document.getElementById("move-folder-select");
const moveConfirmBtn = document.getElementById("move-confirm");

moveCloseBtn.addEventListener("click", () => (moveModal.style.display = "none"));
window.addEventListener("click", (e) => {
  if (e.target === moveModal) moveModal.style.display = "none";
});

async function openMoveModal(fileName) {
  moveTarget = fileName;

  try {
    const res = await fetch("/api/list?path=");
    if (!res.ok) throw new Error("Failed to load folders");
    const data = await res.json();

    moveSelect.innerHTML = "";

    data.folders.forEach((f) => {
      if (currentPath.split("/").pop() === f) return; // Skip current folder
      const opt = document.createElement("option");
      opt.value = f;
      opt.textContent = f;
      moveSelect.appendChild(opt);
    });

    moveModal.style.display = "block";
  } catch (err) {
    showToast("Error loading folders: " + err.message, "error");
  }
}

moveConfirmBtn.addEventListener("click", async () => {
  if (!moveTarget) return;

  const destination = moveSelect.value;
  if (!destination) return showToast("Select a destination folder.", "warning");

  try {
    const res = await fetch("/api/move-file", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        path: currentPath,
        file: moveTarget,
        destination: destination,
      }),
    });

    const data = await res.json();

    if (data.success) {
      showToast(`File "${moveTarget}" moved to "${destination}"`, "success");
      loadPath(currentPath);
      moveModal.style.display = "none";
    } else {
      showToast(data.error || "Move failed", "error");
    }
  } catch (err) {
    showToast("Error moving file: " + err.message, "error");
  }
});

// -----------------------------
// Render Items
// -----------------------------
function renderItems(data) {
  filesGrid.innerHTML = "";
  const container = document.createElement("div");
  container.className = "grid";

  // Folders
  data.folders.forEach((folder) => {
    const folderCard = document.createElement("div");
    folderCard.className = "folder-card";
    folderCard.dataset.name = folder;
    folderCard.dataset.type = "folder";
    folderCard.innerHTML = `
      <div class="folder-actions">
        <button class="folder-actions-btn">⋮</button>
        <div class="folder-menu">
          <button class="rename-btn">Rename</button>
          <button class="delete-btn">Delete</button>
        </div>
      </div>
      <div class="folder-icon">📁</div>
      <div class="folder-name">${folder}</div>
    `;

    folderCard.addEventListener("click", (e) => {
      if (!e.target.closest(".folder-actions")) navigateToFolder(folder);
    });

    container.appendChild(folderCard);
  });

  // Files
  data.files.forEach((file) => {
    const fileCard = document.createElement("div");
    fileCard.className = "file-card";
    fileCard.dataset.name = file;
    fileCard.dataset.type = "file";
    fileCard.innerHTML = `
      <div class="folder-actions">
        <button class="folder-actions-btn">⋮</button>
        <div class="folder-menu">
          <button class="rename-btn">Rename</button>
          <button class="delete-btn">Delete</button>
          <button class="move-btn">Move</button>
        </div>
      </div>
      <div class="folder-icon">📄</div>
      <div class="item-name">${file}</div>
    `;

fileCard.addEventListener("click", (e) => {
  if (e.target.closest(".folder-actions")) return; // <-- ignore clicks on 3-dot menu
  const filePath = currentPath ? `${currentPath}/${file}` : file;
  window.open(`/api/view-file?path=${encodeURIComponent(filePath)}`, "_blank");
});



    container.appendChild(fileCard);
  });

  filesGrid.appendChild(container);
}

// -----------------------------
// Rename Modal
// -----------------------------
const renameModal = document.getElementById("rename-folder-modal");
const oldFolderInput = document.getElementById("old-folder-name");
const newFolderInput = document.getElementById("rename-new-folder-name");
const renameConfirmBtn = document.getElementById("rename-folder-confirm");
const renameCloseBtn = renameModal.querySelector(".close-btn");

let folderToRename = "";

function openRenameModal(oldName) {
  folderToRename = oldName;
  oldFolderInput.value = oldName;
  newFolderInput.value = oldName;
  renameModal.style.display = "block";
  newFolderInput.focus();
}

renameCloseBtn.addEventListener("click", () => (renameModal.style.display = "none"));
window.addEventListener("click", (e) => {
  if (e.target === renameModal) renameModal.style.display = "none";
});

renameConfirmBtn.addEventListener("click", async () => {
  const newName = newFolderInput.value.trim();
  if (!newName || newName === folderToRename)
    return showToast("Enter a valid new name.", "warning");

  try {
    const res = await fetch("/api/rename-folder", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        path: currentPath,
        old_name: folderToRename,
        new_name: newName,
      }),
    });

    const data = await res.json();
    if (data.success) {
      showToast(`Folder renamed to "${newName}"`, "success");
      loadPath(currentPath);
      renameModal.style.display = "none";
    } else {
      showToast(data.error || "Failed to rename folder", "error");
    }
  } catch {
    showToast("Error renaming folder", "error");
  }
});

// -----------------------------
// Sidebar + Breadcrumb
// -----------------------------
function renderSidebar(folders) {
  foldersGrid.innerHTML = "";

  const topFolders = ["Confidential Folder", "Restricted"];
  const otherFolders = folders.filter(f => !topFolders.includes(f));

  const createFolderDiv = (folder) => {
    const div = document.createElement("div");
    div.className = "side-folder";
    div.dataset.path = folder;

    let icon = "📁";
    if (folder === "Confidential Folder") icon = "🔒";
    if (folder === "Restricted") icon = "🚫";

    const spanIcon = document.createElement("span");
    spanIcon.textContent = icon;
    spanIcon.style.marginRight = "6px";

    div.prepend(spanIcon);
    div.appendChild(document.createTextNode(folder));

    div.addEventListener("click", () => loadPath(div.dataset.path));
    return div;
  };

  topFolders.forEach(f => {
    if (folders.includes(f)) foldersGrid.appendChild(createFolderDiv(f));
  });

  if (topFolders.some(f => folders.includes(f)) && otherFolders.length > 0) {
    const hr = document.createElement("hr");
    hr.style.border = "0";
    hr.style.borderTop = "1px solid var(--muted)";
    hr.style.margin = "6px 0";
    foldersGrid.appendChild(hr);
  }

  otherFolders.forEach(f => {
    foldersGrid.appendChild(createFolderDiv(f));
  });
}

function renderBreadcrumb() {
  breadcrumb.innerHTML = "";
  const parts = currentPath.split("/").filter(Boolean);

  const rootSpan = document.createElement("span");
  rootSpan.textContent = "📂 Records Files";
  rootSpan.className = "breadcrumb-item";
  rootSpan.dataset.path = "";
  breadcrumb.appendChild(rootSpan);

  let build = "";
  parts.forEach((p, idx) => {
    const sep = document.createElement("span");
    sep.textContent = "›";
    sep.className = "breadcrumb-sep";
    breadcrumb.appendChild(sep);

    build += (build ? "/" : "") + p;

    const span = document.createElement("span");
    span.textContent = p;
    span.className = "breadcrumb-item";
    span.dataset.path = build;
    if (idx === parts.length - 1) span.classList.add("current");
    breadcrumb.appendChild(span);
  });
}

// -----------------------------
// Navigation
// -----------------------------
async function navigateToFolder(folder) {
  const newPath = currentPath ? `${currentPath}/${folder}` : folder;
  await loadPath(newPath);
}

async function loadPath(path = "") {
  try {
    const res = await fetch(`/api/list?path=${encodeURIComponent(path)}`);
    if (!res.ok) throw new Error("Failed to fetch folder list");

    const data = await res.json();
    currentPath = path;

    renderItems(data);
    renderBreadcrumb();
    // renderSidebar(data.folders);

    backBtn.classList.toggle("active", !!currentPath);
    backBtn.disabled = !currentPath;
  } catch (err) {
    showToast("Error loading folder: " + err.message, "error");
  }
}

backBtn.addEventListener("click", () => {
  const parts = currentPath.split("/").filter(Boolean);
  parts.pop();
  loadPath(parts.join("/"));
});

breadcrumb.addEventListener("click", (e) => {
  const span = e.target.closest(".breadcrumb-item");
  if (!span || span.classList.contains("current")) return;
  loadPath(span.dataset.path || "");
});

// -----------------------------
// New Folder Modal
// -----------------------------
btnNew.addEventListener("click", () => {
  folderInput.value = "";
  modal.style.display = "block";
  folderInput.focus();
});

closeBtn.addEventListener("click", () => (modal.style.display = "none"));
window.addEventListener("click", (e) => {
  if (e.target === modal) modal.style.display = "none";
});

confirmBtn.addEventListener("click", async () => {
  const folderName = folderInput.value.trim();
  if (!folderName) return showToast("Please enter a folder name.", "warning");

  try {
    const res = await fetch("/api/create-folder", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: currentPath, name: folderName }),
    });

    const data = await res.json();
    if (!res.ok || !data.success) throw new Error(data.error || "Failed");

    showToast(`Folder "${folderName}" created successfully!`, "success");
    loadPath(currentPath);
    modal.style.display = "none";
  } catch (err) {
    showToast("Error creating folder: " + err.message, "error");
  }
});

// -----------------------------
// Upload Modal (robust binding)
// -----------------------------
function openUploadModal() {
  const uploadModal = document.getElementById("upload-modal");
  const uploadFileInput = document.getElementById("upload-file-input");
  const uploadScanCheckbox = document.getElementById("upload-scan-checkbox");
  if (!uploadModal) return;
  if (uploadFileInput) uploadFileInput.value = "";
  if (uploadScanCheckbox) uploadScanCheckbox.checked = false;
  uploadModal.style.display = "block";
}

function closeUploadModal() {
  const uploadModal = document.getElementById("upload-modal");
  if (!uploadModal) return;
  uploadModal.style.display = "none";
}

// Attach event listeners if elements exist; otherwise use delegated click.
const uploadModal = document.getElementById("upload-modal");
const uploadCloseBtn = uploadModal ? uploadModal.querySelector(".upload-close") : null;
const uploadCancelBtn = document.getElementById("upload-cancel");
const uploadConfirmBtn = document.getElementById("upload-confirm");

if (btnUpload) {
  btnUpload.addEventListener("click", openUploadModal);
} else {
  // Delegate: in case the UI was rendered differently
  document.addEventListener("click", (e) => {
    if (e.target && e.target.id === "btn-upload") openUploadModal();
  });
}

if (uploadCloseBtn) uploadCloseBtn.addEventListener("click", closeUploadModal);
if (uploadCancelBtn) uploadCancelBtn.addEventListener("click", closeUploadModal);
window.addEventListener("click", (e) => {
  const um = document.getElementById("upload-modal");
  if (um && e.target === um) closeUploadModal();
});

if (uploadConfirmBtn) {
  uploadConfirmBtn.addEventListener("click", async () => {
    const uploadFileInput = document.getElementById("upload-file-input");
    const uploadScanCheckbox = document.getElementById("upload-scan-checkbox");
    const files = uploadFileInput ? uploadFileInput.files : null;
    if (!files || files.length === 0) return showToast("Please choose a file to upload.", "warning");

    const file = files[0];
    const form = new FormData();
    form.append("file", file);
    form.append("path", currentPath || "");
    form.append("scan", uploadScanCheckbox && uploadScanCheckbox.checked ? "true" : "false");

    try {
      const res = await fetch("/api/upload", { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok || !data.success) {
        showToast(data.error || "Upload failed", "error");
        return;
      }

      showToast(`Uploaded ${data.filename}` , "success");
      closeUploadModal();
      // If we uploaded directly into current view, refresh
      loadPath(currentPath);
    } catch (err) {
      showToast("Upload error: " + err.message, "error");
    }
  });
}

// -----------------------------
// Delete Modal
// -----------------------------
let deleteTarget = null;
const deleteModal = document.getElementById("delete-confirm-modal");
const deleteConfirmBtn2 = deleteModal.querySelector(".btn.confirm");
const deleteCancelBtn = deleteModal.querySelector(".btn.cancel");

document.addEventListener("click", (e) => {
  const card = e.target.closest(".file-card, .folder-card");

  if (e.target.classList.contains("folder-actions-btn") && card) {
    const menu = card.querySelector(".folder-menu");
    document.querySelectorAll(".folder-menu.show").forEach(m => {
      if (m !== menu) m.classList.remove("show");
    });
    menu.classList.toggle("show");

    e.stopPropagation(); // <-- prevent parent click
    return;
  }

  // Close all menus if click outside
  document.querySelectorAll(".folder-menu.show").forEach(m => m.classList.remove("show"));

  if (!card) return;
  if (e.target.classList.contains("move-btn")) {
    const fileName = card.querySelector(".item-name").textContent;
    openMoveModal(fileName);
  }

  if (e.target.classList.contains("rename-btn")) {
    const oldName = card.querySelector(".folder-name, .item-name").textContent;
    openRenameModal(oldName);
  }

  if (e.target.classList.contains("delete-btn")) {
    deleteTarget = card;
    deleteModal.style.display = "block";
  }
});

deleteCancelBtn.addEventListener("click", () => {
  deleteModal.style.display = "none";
  deleteTarget = null;
});

window.addEventListener("click", (e) => {
  if (e.target === deleteModal) {
    deleteModal.style.display = "none";
    deleteTarget = null;
  }
});

deleteConfirmBtn2.addEventListener("click", async () => {
  if (!deleteTarget) return;

  const name = deleteTarget.dataset.name;
  const type = deleteTarget.dataset.type;
  const endpoint = type === "folder" ? "/api/delete-folder" : "/api/delete-file";

  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: currentPath, name }),
    });

    if (!res.ok) throw new Error("Server error");

    const data = await res.json();
    if (data.success) {
      showToast(`Deleted "${name}"`, "success");
      loadPath(currentPath);
    } else {
      showToast(data.error || "Failed to delete", "error");
    }
  } catch (err) {
    showToast("Error deleting: " + err.message, "error");
  } finally {
    deleteModal.style.display = "none";
    deleteTarget = null;
  }
});

// -----------------------------
// Initial Load
// -----------------------------
// Attach admin button listener inside init
async function init() {
  const res = await fetch("/api/list?path=");
  const data = await res.json();
  renderSidebar(data.folders);
  loadPath("");

  document.getElementById("nav-change-admin").addEventListener("click", function() {
    window.location.href = "changeprofilepass.html";
  });
}


init();

// -----------------------------
// Menu Button / Navigation Toggle
// -----------------------------
const menuBtn = document.getElementById("menu-btn");
const nav = document.getElementById("navigation");
const navOverlay = document.getElementById("navigation-overlay");
const closeNavBtn = document.getElementById("close-navigation");

menuBtn.addEventListener("click", () => {
  nav.classList.add("active");
  navOverlay.classList.add("active");
});

closeNavBtn.addEventListener("click", () => {
  nav.classList.remove("active");
  navOverlay.classList.remove("active");
});

navOverlay.addEventListener("click", () => {
  nav.classList.remove("active");
  navOverlay.classList.remove("active");
});



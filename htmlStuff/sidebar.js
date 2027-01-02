const pages = [
  
    { name: "Home", href: "index.html" },
    { name: "Transactions", href: "transactions.html" },
    { name: "Import", href: "import.html" },
    { name: "Budgeting", href: "budgeting.html" },
    { name: "Settings", href: "settings.html" },
    
//each of the pages in the sidebar, name of it, icon, and link to page

];

const current = location.pathname.split("/").pop(); // Get the current page name from the URL

const navigation = document.createElement("nav");
// Create a navigation element
navigation.id = "sidebar"; // Set the ID of the navigation element to "sidebar"

for(const p of pages){
    const button = document.createElement("button");

    button.textContent = p.name; // Set the button text to the page name

    if(p.href === current){ 
        button.classList.add("active"); // Add the "active" class to the button if it corresponds to the current page
    }
    button.addEventListener("click", () => { location.href = p.href + "?v=" + Date.now(); }); // Add a click event listener to navigate to the corresponding page when the button is clicked, makes it load a new adress so no cached page info is used
    navigation.appendChild(button);
}



document.body.insertBefore(navigation, document.body.firstChild); // Insert the navigation element at the beginning of the body


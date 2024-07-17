/* -----------------------------------------------
   Title:          CSIRO Branding
   Created by:     Louise Ord 2022-06-20
   Last edited by: Louise Ord 2024-04-08
  
   Dynamically applies CSIRO branding. 
   
  ----------------------------------------------- */

  /* Detect document nodes as apply stying as appropriate 
  ------------------------------------------------------- */ 
  var branding_observed = null;
  var navbar_observed = null;
  var page_content_observed = null;
  var currHeader = 0;
  var currNavbar = 0;
  
  // Function to handle each new mutation to the document
  let observer = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
      if (!mutation.addedNodes) return;
  
      for (let i = 0; i < mutation.addedNodes.length; i++) {
        // do things to your newly added nodes here
        let node = mutation.addedNodes[i];
  
        // When the branding ct-wrapper exists observe branding wrapper 
        branding = document.querySelector('.ct-wrapper');
        if (branding !== null & branding_observed === null) {
          resizeObserver.observe(branding);
          branding_observed = 1;
        }

        // When the navbar exists observe navbar
        navbar = document.querySelector('.navbar');
        if (navbar !== null & navbar_observed === null) {
          resizeObserver.observe(navbar);
          navbar_observed = 1;
        }

        // When the _pages_content exists, style the nav-link elements
        page_content = document.querySelector('#_pages_content');
        if (page_content !== null & page_content_observed === null) {

          href = window.location.href

          $(".nav-link").each(function() {
            if (this.href == href) {
                this.style.color='#FFFFFF';
                this.closest('.nav-item').style.borderColor='#00A9CE';
            }
          })

           page_content_observed = 1;
        }

        // Stop observing nodes
        if (branding_observed !== null & navbar_observed !== null & page_content_observed !== null) {
          observer.disconnect();

          // Initiate sidebar top according to height of navbar and ct-wrapper elements
          const sidebar = document.getElementById("sidebar-body");
          if (sidebar !== null) {
            navbar = document.querySelector('.navbar');
            branding = document.querySelector('.ct-wrapper');
            const top = parseInt(getComputedStyle(branding).height) + parseInt(getComputedStyle(navbar).height) - 20;
            sidebar.style.top = top+"px";
          }
        }

      }
    });
  });

  // Observe the each node element as it is added to the document
  $( document ).ready(function() {
    observer.observe(document.body, {
        childList: true, subtree: true, attributes: false, characterData: false
    });
  });
  

  // Function to observe an element resize
  const resizeObserver = new ResizeObserver(entries => {

    for (let entry of entries) { 
      var entryClass = $(entry.target).attr("class");
      var entryHeight = entry.contentBoxSize[0].blockSize;

      // CSIRO branding banner resize adjusts sidebar top size
      if (entryClass == "ct-wrapper") {

        if (currHeader != entryHeight) {
          const sidebar = document.getElementById("sidebar-body");
          const navbar = document.querySelector('.navbar');
          if (sidebar !== null & navbar !== null) {
            const top = entryHeight + parseInt(getComputedStyle(navbar).height) - 20;
            sidebar.style.top = top+"px";
          }
          currHeader = entryHeight;
        }
      }   

      // CSIRO navbar resize adjusts sidebar top size
      if (entryClass.includes("navbar")) {

        if (currNavbar != entryHeight) {
          const sidebar = document.getElementById("sidebar-body");
          const branding = document.querySelector('.ct-wrapper');
          if (sidebar !== null & branding !== null) {
            const style = getComputedStyle(sidebar);
            const top = entryHeight + parseInt(getComputedStyle(branding).height) - 20;
            sidebar.style.top = top+"px";
          }
          currNavbar = entryHeight;
        }
      }   

    }
  });
  
  // Observe click event
  document.addEventListener("click",
  function(e) {       

    // If click event is a navbar link
    if (e.target.classList.contains('nav-link')){

      // Colour the navbar link elements to indicate active element
      for (var i = 0; i < document.getElementsByClassName("nav-link").length; i++ ) {
          document.getElementsByClassName("nav-link")[i].style.color='#FFFFFF70';
          document.getElementsByClassName("nav-item")[i].style.borderColor='transparent';
      }
      e.target.style.color='#FFFFFF';
      e.target.closest('.nav-item').style.borderColor='#00A9CE';

      setTimeout(function() {
        // If a sidebar exists and the ct-wrapper is open, adjust the top style of the sidebar
        const ct_wrapper = document.querySelector(".ct-wrapper");       
        const navbar = document.querySelector('.navbar');
        const sidebar = document.getElementById("sidebar-body");
        if (sidebar !== null) {         
          sidebar.style.top = navbar.offsetHeight + ct_wrapper.offsetHeight - 20 + "px";
        }
      }, 200);
            
    }

    // If click event is the sidebar toggle
    if (e.target.classList.contains('sb-toggle') | e.target.classList.contains('fa-angle-right') | e.target.classList.contains('fa-angle-left')){

      setTimeout(function() {
        // If a sidebar exists and the ct-wrapper is open, adjust the top style of the sidebar
        const ct_wrapper = document.querySelector(".ct-wrapper");
        const sidebar = document.getElementById("sidebar-body");
        const navbar = document.querySelector('.navbar');
        if (sidebar !== null) {  
          sidebar.style.top = navbar.offsetHeight + ct_wrapper.offsetHeight - 20 + "px";
        } 
      }, 200);
            
    }

  });

// Client side functions
window.dash_clientside = Object.assign({}, window.dash_clientside, {
  clientside: {
      detect_height: function(href) {
        var w = window.innerWidth;
        var h = document.documentElement.clientHeight;
        console.log("trigger height change")
        return h
      }
  }
});
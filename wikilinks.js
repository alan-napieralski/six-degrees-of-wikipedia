const wtf = require('wtf_wikipedia');

const get_wiki_links = async (page_name) => {
    let doc = await wtf.fetch(page_name)
    let links = doc.links().map(link => link.page())

    // Output links as JSON
    console.log(JSON.stringify(links));
};

// Get the page name from the command-line arguments
const pageName = process.argv[2];

if (!pageName) {
    console.error("Usage: node script.js <Wikipedia_Page_Name>");
    process.exit(1);
}

get_wiki_links(pageName);

[![Project Status: Active – The project has reached a stable, usable state and is being actively developed.](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)


ckanext-stadtzh-theme
=====================

Theme for the [Open Data Portal for the City of Zurich](https://data.stadt-zuerich.ch/).

## Cleanup commands

The cleanup commands for orphaned DataStore tables and resource files are provided by
[ckanext-ogdchcommands](https://github.com/opendata-swiss/ckanext-ogdchcommands): `ckan ogdch cleanup_datastore` and
`ckan ogdch cleanup_filestore_orphans`.

## Logic for Autosuggestion

This extension currently provides one action to collect autosuggestions
from the solr handler `/suggest`: 
The action is `ogdzh_autosuggest` with the paramters:

 - `q`: the search term 
 - `cfq`: the context: possible context are all facet names. They can be added using `AND`.   

Here are some examples for api calls to get the autosuggestions:
```
http://stadtzh.lo/api/3/action/ogdzh_autosuggest?q=velo&cfq=geodaten AND csv
http://stadtzh.lo/api/3/action/ogdzh_autosuggest?q=velo&cfq=geodaten
http://stadtzh.lo/api/3/action/ogdzh_autosuggest?q=velo&cfq=jpeg
```

The logic will only work if solr has generated autosuggestions. 
This can be tested with the command:
```
http://stadtzh.lo:8983/solr/ckan/suggest?wt=json&suggest.count=100&suggest.q=velo
```

### Remarks

- When facets are added in the future autocomplete-ogdzh-facet-search.js must be adapted 
  to filter for these facets in its context search.

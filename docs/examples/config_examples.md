# config examples

Supported commands: `fab config -h`

- [Clearing cache](#clearing-cache)
- [Getting a configuration setting](#getting-a-configuration-setting)
- [Listing CLI configuration settings](#listing-cli-configuration-settings)
- [Setting a configuration setting](#setting-a-configuration-setting)

### Clearing cache
Delete all CLI caches.

```
fab:/$ config clear-cache
* Cleared the cache
```

### Getting a configuration setting
Print the value of a given configuration key.

```
fab:/$ config get mode
interactive
```

### Listing CLI configuration settings
Print a list of configuration keys and values.

```
fab:/$ config ls
```

### Setting a configuration setting
Update configuration with a value for the given key. See all [configurations settings](../environment.md#settings).

```
# enable/disable cache
fab:/$ config set cache_enabled true

# enable/disable debug
fab:/$ config set debug_enabled true

# allow auth fallback to plain text
fab:/$ config set encryption_fallback_enabled true

# cancel jobs when timeout
fab:/$ config set job_cancel_ontimeout false

# set Labels definition for CLI
fab:/$ config set local_definition_labels /tmp/labels.json

# switch fab mode
fab:/$ config set mode command_line (allowed values: interactive, command_line)
* Configuration 'mode' set to 'command_line'

# list items in certain order for ls (allowed values: byname, bytype)
fab:/$ config set output_item_sort_criteria bytype

# enable/disable showing all Fabric elements
fab:/$ config set show_hidden true

# set Azure subscription
fab:/$ config set default_az_subscription_id 00000000-0000-0000-0000-000000000000
            
# set Azure resource group
fab:/$ config set default_az_resource_group myresourcegroup

# set location
fab:/$ config set default_az_location westeurope

# set Fabric admin 
fab:/$ config set default_az_admin fab@microsoft.com

# set Fabric capacity
fab:/$ config set default_capacity Trial-0000

# set default UX experience for open (allowed values: powerbi, fabric)
fab:/$ config set default_open_experience powerbi
```

>[See all examples](../examples.md)
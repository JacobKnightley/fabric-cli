# config examples

Supported commands: `config -h`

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
# switch fab mode
fab:/$ config set mode command_line
* Configuration 'mode' set to 'command_line'
Exiting interactive mode. Goodbye!

# enable/disable debug
fab:/$ config set debug_enabled true

# enable/disable cache
fab:/$ config set cache_enabled true

# enable/disable showing all Fabric elements
fab:/$ config set show_hidden true

# allow auth fallback to plain text
fab:/$ config set encryption_fallback_enabled true

# cancel jobs when timeout
fab:/$ config set job_cancel_ontimeout false

# list items in certain order for ls
fab:/$ config set output_item_sort_criteria bytype

# set Labels definition for CLI
fab:/$ config set local_definition_labels /tmp/labels.json

# set default UX experience for open
fab:/$ config set default_open_experience powerbi

# set Fabric capacity
fab:/$ config set default_capacity Trial-0000

# set Azure subscription
fab:/$ config set default_az_subscription_id 00000000-0000-0000-0000-000000000000
            
# set Azure resource group
fab:/$ config set default_az_resource_group myresourcegroup

# set location
fab:/$ config set default_az_location westeurope

# set Fabric admin 
fab:/$ config set default_az_admin fab@microsoft.com
```

>[See all examples](../examples.md)
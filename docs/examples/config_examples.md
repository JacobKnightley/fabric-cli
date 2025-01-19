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
fab:/$ config get fab_mode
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
fab:/$ config set fab_mode command_line
* Configuration 'fab_mode' set to 'command_line'
Exiting interactive mode. Goodbye!

# enable/disable debug
fab:/$ config set fab_debug_enabled true

# enable/disable cache
fab:/$ config set fab_cache_enabled true

# enable/disable showing all Fabric elements
fab:/$ config set fab_show_hidden true

# allow auth fallback to plain text
fab:/$ config set fab_encryption_fallback_enabled true

# set Labels definition for CLI
fab:/$ config set fab_local_definition_labels /tmp/labels.json

# set Fabric capacity
fab:/$ config set fab_default_capacity Trial-0000

# set Azure subscription
fab:/$ config set fab_default_az_subscription_id 00000000-0000-0000-0000-000000000000
            
# set Azure resource group
fab:/$ config set fab_default_az_resource_group myresourcegroup

# set location
fab:/$ config set fab_default_az_location westeurope

# set Fabric admin 
fab:/$ config set fab_default_az_admin fab@microsoft.com
```

>[See all examples](../examples.md)
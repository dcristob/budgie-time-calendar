project(
  'budgie-time-calendar',
  version: '0.1.0',
  meson_version: '>= 0.59.0',
  default_options: ['warning_level=2'],
)

# Budgie applets install under <libdir>/budgie-desktop/plugins. We resolve
# this via pkg-config so the install path is correct on every distribution
# (Arch, Ubuntu Budgie, Fedora, Solus, …) without any per-distro patching.
budgie_dep = dependency('budgie-3.0')

prefix      = get_option('prefix')
libdir      = get_option('libdir')
datadir     = get_option('datadir')

plugin_dir  = prefix / libdir / 'budgie-desktop' / 'plugins' / 'budgie-time-calendar'
schema_dir  = prefix / datadir / 'glib-2.0' / 'schemas'

subdir('data')
subdir('src')

# Recompile system schemas after install so the new schema is picked up.
gnome = import('gnome')
gnome.post_install(glib_compile_schemas: true)

project('lenovo-power-control', version: '2.0.2', license: 'MIT', meson_version: '>=0.61.0')
id = 'io.github.mrshoaibxbd.LenovoPowerControl'
share = get_option('datadir')
install_subdir('src/lenovo_power_control', install_dir: get_option('module_dir'), exclude_directories: ['__pycache__'])
install_data('data/lenovo-power-control', install_dir: get_option('bindir'), install_mode: 'rwxr-xr-x')
conf = configuration_data()
conf.set('MODULE_DIR', get_option('module_dir'))
configure_file(input: 'helper/lenovo-power-control-helper.in',
               output: 'lenovo-power-control-helper', configuration: conf,
               install: true, install_dir: 'libexec/lenovo-power-control',
               install_mode: 'rwxr-xr-x')
install_data('data'/id+'.desktop', install_dir: share/'applications')
install_data('data'/id+'.policy', install_dir: share/'polkit-1/actions')
install_data('data'/id+'.svg', install_dir: share/'icons/hicolor/scalable/apps')
install_data('data'/id+'.gschema.xml', install_dir: share/'glib-2.0/schemas')
install_data('data'/id+'.metainfo.xml', install_dir: share/'metainfo')

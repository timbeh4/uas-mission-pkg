from setuptools import find_packages, setup

package_name = 'uas_mission_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='tim',
    maintainer_email='tim@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'coordinate_fly_to = uas_mission_pkg.coordinate_fly_to:main',
            'coordinate_reposition = uas_mission_pkg.coordinate_reposition:main',
            'coordinate_publisher = uas_mission_pkg.coordinate_publisher:main'
        ],
    },
)

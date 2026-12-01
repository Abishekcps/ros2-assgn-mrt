from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'rover_power'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='abit',
    maintainer_email='abishekcps@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
           'talker = py_pubsub.publisher_member_function:main',
           'listener = py_pubsub.subscriber_member_function:main',
           'power_node = rover_power.power_node:main',
           'health_node = rover_power.health_node:main',
           'monitor_node = rover_power.monitor_node:main',
        ],
    },
)
